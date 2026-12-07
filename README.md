# Cloud Study Timer

A containerized web application built with Python (Flask) and hosted on AWS that helps students track focus sessions and automatically logs completed study history to a cloud database.

---

## 1. Problem & Solution
* **Problem:** Students often lose track of study sessions across devices or rely on local browser timers that wipe history when tabs close. Meanwhile, deploying web applications manually on cloud servers is error-prone and difficult to secure.
* **Solution:** **Cloud Study Timer** provides a persistent, cloud-backed Pomodoro/study timer deployed entirely via **Infrastructure as Code (Terraform)** and automated **CI/CD (GitHub Actions)**. Completed study sessions are saved to **Amazon DynamoDB** using least-privilege IAM permissions, while container builds are automatically tested and scanned for vulnerabilities before deployment.

---

## 2. Cloud Provider & AWS Services Used
* **Cloud Provider:** Amazon Web Services (AWS — `us-west-2`)
* **Compute & Containers:** Amazon ECS (Fargate) running a Dockerized Python/Flask application
* **Container Registry:** Amazon ECR (with automated image scanning on push)
* **Database:** Amazon DynamoDB (`PAY_PER_REQUEST` serverless NoSQL table)
* **Security & Identity:** AWS IAM (separate Task Execution Role and least-privilege Task Role) & VPC Security Groups
* **Observability:** Amazon CloudWatch Logs (`/ecs/cloud-study-timer`)
* **Automation:** Terraform (IaC) & GitHub Actions (CI/CD + Trivy vulnerability scanning)

---

## 3. Architecture Diagram & Explanation

![Architecture Diagram](docs/architecture.png)

1. **User Traffic:** Users access the web interface over HTTP (`port 8080`), protected by an AWS VPC Security Group that restricts inbound access strictly to port `8080`.
2. **Application Tier (Amazon ECS Fargate):** Runs the containerized Flask web app (`gunicorn` WSGI server) and serves both the frontend UI (`/`) and REST API endpoints (`/api/sessions`, `/health`).
3. **Database Tier (Amazon DynamoDB):** Stores completed study sessions (`session_id`, `topic`, `duration_seconds`, `completed_at`).
4. **CI/CD Pipeline (GitHub Actions):** On every push to `main`, GitHub Actions runs `pytest`, builds the Docker image, scans it with **Trivy**, pushes the verified image to **Amazon ECR**, and triggers a rolling ECS deployment.

---

## 4. Prerequisites & Software Installation
To run or deploy this project locally, install:
* **Python 3.11+**
* **Docker Desktop**
* **AWS CLI v2** (configured via `aws configure`)
* **Terraform v1.5+**
* **Git**

---

## 5. Local Setup & Running the App
1. **Clone the repository:**
   ```bash
   git clone https://github.com<YOUR_GITHUB_USERNAME>/aws-cloud-study-timer.git
   cd aws-cloud-study-timer
   ```
2. **Install Python dependencies and run locally:**
   ```bash
   cd app
   python -m pip install -r requirements.txt
   python app.py
   ```
3. Open `http://localhost:8080` in your browser. *(When running locally without `DYNAMODB_TABLE` set, the app automatically uses in-memory storage so you can test the timer immediately.)*

---

## 6. Running Automated Tests
Unit and API validation tests are written with `pytest` in `app/test_app.py`. They verify the `/health` endpoint, homepage rendering, valid session creation (`POST /api/sessions`), session retrieval (`GET /api/sessions`), and input validation (`HTTP 400` on invalid durations).

```bash
cd app
python -m pytest -v
```

---

## 7. Terraform Infrastructure Deployment
1. **Provision the ECR repository and DynamoDB table:**
   ```bash
   cd terraform
   terraform init
   terraform apply -target="aws_ecr_repository.app_repo" -target="aws_dynamodb_table.study_sessions" -auto-approve
   ```
2. **Build and push the initial Docker image to Amazon ECR:**
   ```powershell
   cd ..
   \$acct = "<YOUR_AWS_ACCOUNT_ID>"
   ecr = acct + ".dkr.ecr.us-west-2.amazonaws.com"
   \$pass = aws ecr get-login-password --region us-west-2
   docker login -u AWS -p pass ecr
   docker build -t cloud-study-timer .
   docker tag cloud-study-timer:latest "\$ecr/cloud-study-timer:latest"
   docker push "\$ecr/cloud-study-timer:latest"
   ```
3. **Deploy IAM roles, networking, CloudWatch logs, and ECS Fargate:**
   ```bash
   cd terraform
   terraform apply -auto-approve
   ```
4. **Cleanup (Teardown):** To avoid ongoing AWS charges after testing, run:
   ```bash
   terraform destroy -auto-approve
   ```

---

## 8. Identity Management & Security Practices
* **Separation of Duties (Two IAM Roles):**
  * `cloud-study-timer-ecs-exec-role`: Used strictly by the ECS control plane to pull images from ECR and send container logs to CloudWatch.
  * `cloud-study-timer-ecs-task-role`: Used by the running Flask container.
* **Least-Privilege Permissions:** Instead of granting broad `AmazonDynamoDBFullAccess` or `AdministratorAccess`, the container's IAM policy grants **only** `dynamodb:PutItem`, `dynamodb:GetItem`, and `dynamodb:Scan` scoped exclusively to the ARN of the `cloud-study-timer-sessions` table.
* **Credential Protection:** No AWS keys or `.tfstate` files are committed to GitHub (enforced via `.gitignore`). CI/CD credentials are stored securely in **GitHub Encrypted Secrets** (`AWS_ACCESS_KEY_ID` and `AWS_SECRET_ACCESS_KEY`).
* **Container Vulnerability Scanning:** Every image build is scanned for `CRITICAL` CVEs using **Trivy** in GitHub Actions and **ECR Scan-on-Push** before deployment.

---

## 9. How the CI/CD Pipeline Works
Defined in `.github/workflows/ci-cd.yml`, the pipeline triggers automatically on every push to `main`:
1. **Test (`pytest`):** Installs dependencies and runs automated unit/API tests. If any test fails, the pipeline stops.
2. **Security Scan (`Trivy`):** Builds the Docker container and scans OS packages and Python libraries for `CRITICAL` vulnerabilities.
3. **Build & Push (`Amazon ECR`):** Authenticates to AWS, tags the image with both the Git commit SHA and `latest`, and pushes it to ECR.
4. **Deploy (`Amazon ECS`):** Forces a new ECS Fargate deployment so the live application updates with zero manual intervention.

---

## 10. Screenshots & Verification

### Live Web Application
![Live Web App](docs/screenshots/live-webapp.png)

### Terraform Infrastructure Provisioning
![Terraform Apply](docs/screenshots/terraform-apply.png)

### Amazon DynamoDB Stored Study Sessions
![DynamoDB Items](docs/screenshots/dynamodb-items.png)

### Least-Privilege IAM Role & Policy
![IAM Permissions](docs/screenshots/iam-permissions.png)

### GitHub Actions CI/CD & Trivy Scan
![GitHub Actions](docs/screenshots/github-actions.png)
