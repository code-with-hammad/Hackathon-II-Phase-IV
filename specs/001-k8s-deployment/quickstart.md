# Quickstart Guide: Todo Chatbot on Kubernetes

## Prerequisites

- Docker Desktop with Kubernetes enabled OR Minikube
- Helm 3.x
- kubectl
- Access to the Todo Chatbot source code

## Setup Minikube (if using Minikube instead of Docker Desktop Kubernetes)

```bash
# Start Minikube with sufficient resources
minikube start --cpus=4 --memory=8192 --disk-size=40g

# Enable ingress addon (if needed)
minikube addons enable ingress
```

## Building Container Images

1. Navigate to the project root directory
2. Build the backend image:
```bash
docker build -t todo-chatbot-backend:latest .
```

3. For the frontend, you'll need to create a separate Dockerfile following Next.js production deployment patterns:
```dockerfile
# frontend/Dockerfile
FROM node:18-alpine AS builder
WORKDIR /app
COPY frontend/package*.json ./
RUN npm ci --silent
COPY frontend/. .
RUN npm run build

FROM node:18-alpine AS runner
WORKDIR /app
ENV NODE_ENV=production
RUN addgroup -g 1001 -S nodejs
RUN adduser -S nextjs -u 1001
COPY --from=builder --chown=nextjs:nodejs /app/public ./public
COPY --from=builder --chown=nextjs:nodejs /app/.next/standalone ./ 
COPY --from=builder --chown=nextjs:nodejs /app/.next/static ./.next/static
USER nextjs
EXPOSE 3000
ENV PORT=3000
CMD ["node", "server.js"]
```

4. Build the frontend image:
```bash
docker build -t todo-chatbot-frontend:latest ./frontend
```

## Deploying with Helm

1. Navigate to the specs/001-k8s-deployment/helm directory (or create it if it doesn't exist)

2. Create the Helm chart structure:
```bash
helm create todo-chatbot
```

3. Customize the Helm templates according to your deployment needs (see next section)

4. Install the Helm release:
```bash
helm install todo-chatbot-release ./todo-chatbot \
  --set backend.image.tag=latest \
  --set frontend.image.tag=latest \
  --set backend.service.type=ClusterIP \
  --set frontend.service.type=ClusterIP
```

## Customizing the Helm Chart

The Helm chart should include:

1. **Backend Deployment**: For the FastAPI application
2. **Frontend Deployment**: For the Next.js application
3. **Backend Service**: To expose the API internally
4. **Frontend Service**: To expose the UI, possibly with LoadBalancer or Ingress
5. **ConfigMap**: For environment variables
6. **Secrets**: For sensitive data like database passwords and auth secrets
7. **PersistentVolumeClaim**: For database persistence (if using in-cluster database)

## Verifying the Deployment

1. Check if all pods are running:
```bash
kubectl get pods
```

2. Check the services:
```bash
kubectl get services
```

3. View logs of the backend:
```bash
kubectl logs -l app=todo-chatbot-backend
```

4. Access the application:
```bash
# If using LoadBalancer service
kubectl get service todo-chatbot-frontend

# If using Ingress
minikube tunnel  # In a separate terminal
kubectl get ingress
```

## Scaling the Application

Scale the frontend or backend independently:
```bash
kubectl scale deployment/todo-chatbot-frontend --replicas=3
kubectl scale deployment/todo-chatbot-backend --replicas=2
```

## Updating the Application

To update with new image versions:
```bash
helm upgrade todo-chatbot-release ./todo-chatbot \
  --set backend.image.tag=new-version \
  --set frontend.image.tag=new-version
```

## Cleanup

To remove the deployment:
```bash
helm uninstall todo-chatbot-release
```