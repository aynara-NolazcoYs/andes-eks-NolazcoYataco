# Arquitectura objetivo

```mermaid
flowchart LR
  U[Usuarios Internet] --> ALB[ALB internet-facing]
  ALB -->|/| FE[frontend 2 pods]
  ALB -->|/api| API[api 2 pods / HPA 2-6]
  API --> DB[(PostgreSQL StatefulSet<br/>PVC 5 Gi gp3)]

  subgraph VPC[VPC 10.0.0.0/16]
    subgraph PUBLIC[Subredes publicas]
      ALB
      NAT[NAT Gateway]
    end
    subgraph PRIVATE[Subredes privadas]
      FE
      API
      DB
      NODES[Nodos EKS]
    end
  end

  GHA[GitHub Actions OIDC] --> ECR[Amazon ECR]
  ECR --> API
  NODES --> CW[CloudWatch / Container Insights]
  PRIVATE --> NAT
```
