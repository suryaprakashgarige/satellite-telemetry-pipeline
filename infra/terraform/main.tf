# infra/terraform/main.tf

provider "kubernetes" {
  config_path = "~/.kube/config" # Assumes local K8s (Docker Desktop/Kind/Minikube)
}

provider "helm" {
  kubernetes {
    config_path = "~/.kube/config"
  }
}

# 1. Deploy Kafka via Confluent Helm Chart (or Bitnami for simplicity in local dev)
resource "helm_release" "kafka" {
  name       = "kafka"
  repository = "https://charts.bitnami.com/bitnami"
  chart      = "kafka"
  namespace  = "telemetry"
  create_namespace = true

  set {
    name  = "replicaCount"
    value = "1"
  }
  
  set {
    name  = "deleteTopicEnable"
    value = "true"
  }
}

# 2. Deploy TimescaleDB
resource "helm_release" "timescaledb" {
  name       = "timescaledb"
  repository = "https://charts.timescale.com/releases"
  chart      = "timescaledb-single"
  namespace  = "telemetry"

  set {
    name  = "replicaCount"
    value = "1"
  }
}

# 3. Deploy MinIO
resource "helm_release" "minio" {
  name       = "minio"
  repository = "https://charts.bitnami.com/bitnami"
  chart      = "minio"
  namespace  = "telemetry"

  set {
    name  = "auth.rootUser"
    value = "minioadmin"
  }
  
  set {
    name  = "auth.rootPassword"
    value = "minioadmin"
  }
}

# 4. Deploy Flink Kubernetes Operator
resource "helm_release" "flink_operator" {
  name       = "flink-operator"
  repository = "https://downloads.apache.org/flink/flink-kubernetes-operator-1.7.0/"
  chart      = "flink-kubernetes-operator"
  namespace  = "flink-operator"
  create_namespace = true

  set {
    name  = "watchNamespaces"
    value = "{telemetry}"
  }
}
