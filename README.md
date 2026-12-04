# Andes Market - práctica AP7

Repositorio base para desplegar una aplicación de tres capas en Amazon EKS con Terraform y Kubernetes.

## Estado

Este repositorio contiene IaC, aplicaciones, manifiestos, carga y pipeline. Las evidencias reales (capturas, URL del ALB y resultado del costo) deben completarse en `docs/informe.md` durante la ejecución en AWS.

## Requisitos

- AWS CLI v2
- Terraform 1.6+
- kubectl compatible con Kubernetes 1.32
- Helm 3
- Docker
- k6

## Configuración

Edita `infra/variables.tf` o usa un archivo local de Terraform (no lo subas):

```hcl
aws_region          = "us-east-2"
cluster_name        = "andes-eks-NolazcoYataco"
kubernetes_version  = "1.32"
node_instance_type  = "t3.small" # o c7i-flex.large si está disponible
student             = "NolazcoYataco"
github_owner        = "aynara-NolazcoYs"
github_repo         = "andes-eks-NolazcoYataco"
github_owner_id     = "207106717"
github_repo_id      = "1483001521"
```

Configure una cuenta nueva de AWS con un Budget antes de desplegar.

## Crear infraestructura

```bash
cd infra
terraform init
terraform plan
terraform apply
```

Para habilitar el pipeline OIDC, define el propietario y repositorio de GitHub en `infra/terraform.tfvars` antes de aplicar. Este archivo está ignorado por Git:

```hcl
github_owner = "aynara-NolazcoYs"
github_repo  = "andes-eks-NolazcoYataco"
github_owner_id = "207106717"
github_repo_id  = "1483001521"
```

Los identificadores numéricos son necesarios porque GitHub los incluye en la identidad OIDC que AWS valida. Aplica Terraform y obtén el ARN del rol:

```bash
terraform -chdir=infra apply
terraform -chdir=infra output -raw github_actions_role_arn
```

En GitHub, abre **Settings → Secrets and variables → Actions → New repository secret** y crea:

- `AWS_ROLE_ARN`: el ARN que imprimió el comando anterior.
- `EKS_CLUSTER_NAME`: `andes-eks-NolazcoYataco`.

El rol confía solo en la rama `main`, puede publicar en el repositorio ECR de la API y tiene permisos de edición limitados al namespace `andes-prod`.

```bash
aws eks update-kubeconfig --region us-east-2 --name andes-eks-NolazcoYataco
kubectl get nodes -o wide
kubectl get pods -n kube-system
kubectl top nodes
```

## Construir y publicar imágenes

```bash
aws ecr get-login-password --region us-east-2 \
  | docker login --username AWS --password-stdin "$(aws sts get-caller-identity --query Account --output text).dkr.ecr.us-east-2.amazonaws.com"

API_ECR=$(terraform -chdir=infra output -raw api_ecr_url)
FRONTEND_ECR=$(terraform -chdir=infra output -raw frontend_ecr_url)

docker build -t "$API_ECR:v1.0.0" apps/api
docker push "$API_ECR:v1.0.0"
docker build -t "$FRONTEND_ECR:v1.0.0" apps/frontend
docker push "$FRONTEND_ECR:v1.0.0"
```

## Desplegar

```bash
kubectl apply -f k8s/namespace.yaml
kubectl -n andes-prod create secret generic postgres-credentials \
  --from-literal=POSTGRES_PASSWORD="$(openssl rand -base64 24)"
kubectl apply -f k8s/storageclass.yaml
kubectl apply -f k8s/configmap.yaml
kubectl apply -f k8s/postgres.yaml

API_ECR=$(terraform -chdir=infra output -raw api_ecr_url)
FRONTEND_ECR=$(terraform -chdir=infra output -raw frontend_ecr_url)
API_ECR="$API_ECR" FRONTEND_ECR="$FRONTEND_ECR" sh scripts/render-and-deploy.sh
kubectl apply -f k8s/ingress.yaml
kubectl apply -f k8s/hpa.yaml
kubectl get ingress -n andes-prod
```

La aplicación crea la tabla `products` automáticamente al iniciar.

## Prueba de HPA

Obtén la URL del ALB:

```bash
ALB=$(kubectl get ingress andes-market -n andes-prod \
  -o jsonpath='{.status.loadBalancer.ingress[0].hostname}')
kubectl get hpa api -n andes-prod -w &
API_URL="http://$ALB" k6 run load-test/load.js
```

Después de terminar la carga, observa que las réplicas vuelven al mínimo.

## Actualización y rollback

```bash
kubectl set image deployment/api api="$API_ECR:v1.1.0" -n andes-prod
kubectl rollout status deployment/api -n andes-prod
kubectl rollout history deployment/api -n andes-prod

# Intento roto; reemplaza la etiqueta por una inexistente
kubectl set image deployment/api api="$API_ECR:v1.2.0-rotto" -n andes-prod
kubectl rollout status deployment/api -n andes-prod
kubectl get pods -n andes-prod
kubectl rollout undo deployment/api -n andes-prod
```

## GitHub Actions

Tras agregar ambos secretos, un push a `main` que cambie `apps/api/**`, `k8s/api.yaml` o el workflow ejecuta el build, publicación en ECR y rollout de la API.

## Observabilidad

Habilita Container Insights desde el repositorio o AWS Console y consulta:

```bash
kubectl logs -n andes-prod deployment/api --tail=100
kubectl logs -n andes-prod deployment/postgres --tail=100
```

## Limpieza obligatoria

```bash
kubectl delete namespace andes-prod --wait=true
cd infra
terraform destroy
aws elbv2 describe-load-balancers
aws ec2 describe-nat-gateways --filter Name=state-values,Name=available
aws ec2 describe-volumes --filters Name=status,Values=available
```

Confirma en AWS Console que no quedan ALB, NAT Gateway, clúster, node groups ni volúmenes EBS disponibles.

## Seguridad

- Nunca subas llaves AWS, `.tfstate`, archivos `.tfvars` ni secretos reales.
- Crea secretos en Kubernetes por línea de comandos.
- Usa recursos etiquetados con `Proyecto=AP7` y `Alumno=<apellido-nombre>`.
