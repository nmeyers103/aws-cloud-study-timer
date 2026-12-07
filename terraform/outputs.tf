output "ecr_repository_url" {
  value = aws_ecr_repository.app_repo.repository_url
}

output "dynamodb_table_name" {
  value = aws_dynamodb_table.study_sessions.name
}

output "ecs_cluster_name" {
  value = aws_ecs_cluster.main.name
}
