# Minikube SQLite Deployment Guide

This guide provides step-by-step instructions for deploying the Todo Chatbot application to Minikube using SQLite as the database.

## Prerequisites

- [Minikube](https://minikube.sigs.k8s.io/docs/start/) installed
- [Helm](https://helm.sh/docs/intro/install/) installed
- [Docker](https://docs.docker.com/get-docker/) installed
- [kubectl](https://kubernetes.io/docs/tasks/tools/) installed

## Deployment Overview

This deployment uses:
- **Backend**: Python FastAPI with SQLite database
- **Frontend**: Next.js React application
- **Database**: SQLite (no PostgreSQL needed)
- **Storage**: PersistentVolumeClaim for database file
- **Service Discovery**: Kubernetes Services

## Quick Start

1. **Clone and navigate to the project:**
   ```bash
   cd Phase-iV Local Deployment
   ```

2. **Run the deployment script:**
   ```bash
   ./deploy-minikube.sh
   ```

3. **Access your application:**
   - Frontend: `http://$(minikube ip):30080` (or URL from script)
   - Backend health: `http://$(minikube ip):30000/health`

## Manual Deployment Steps

### 1. Start Minikube
```bash
minikube start --memory=4096 --cpus=2
```

### 2. Enable Required Addons
```bash
minikube addons enable ingress
minikube addons enable metrics-server
```

### 3. Build Docker Images
```bash
# Set Docker environment to use Minikube
eval $(minikube docker-env)

# Build backend image
cd backend
docker build -t todo-chatbot-backend:latest .
cd ..

# Build frontend image
cd frontend
docker build -t todo-chatbot-frontend:latest .
cd ..
```

### 4. Deploy with Helm
```bash
helm upgrade --install todo-chatbot helm/todo-chatbot \
  --set backend.image.repository=todo-chatbot-backend \
  --set frontend.image.repository=todo-chatbot-frontend
```

### 5. Verify Deployment
```bash
# Check pods
kubectl get pods

# Check services
kubectl get svc

# Check PVC
kubectl get pvc

# Get frontend URL
minikube service todo-chatbot-frontend --url
```

## Configuration Files

### Backend Configuration
- **Database**: SQLite (configured in `backend/db.py`)
- **Storage**: PersistentVolumeClaim at `/app/todo_app.db`
- **Environment**: Production mode

### Frontend Configuration
- **API Base URL**: `http://todo-chatbot-backend-svc:8000`
- **Service Discovery**: Uses Kubernetes service names
- **Environment Variables**: Configured via ConfigMap

### Helm Values
Key configurations in `helm/todo-chatbot/values.yaml`:
- `persistence.enabled: true` - Enables PVC for database
- `backend.replicaCount: 1` - Single backend replica
- `frontend.replicaCount: 1` - Single frontend replica

## Accessing the Application

### Frontend Access
```bash
# Get frontend URL
minikube service todo-chatbot-frontend --url
# Example: http://192.168.49.2:30080
```

### Backend Access
```bash
# Get backend URL
minikube service todo-chatbot-backend --url
# Example: http://192.168.49.2:30000

# Health check
curl http://192.168.49.2:30000/health
```

### Minikube Dashboard
```bash
minikube dashboard
```

## Development and Debugging

### View Logs
```bash
# Backend logs
kubectl logs -f deployment/todo-chatbot-backend

# Frontend logs
kubectl logs -f deployment/todo-chatbot-frontend
```

### Access Shell
```bash
# Backend shell
kubectl exec -it deployment/todo-chatbot-backend -- /bin/bash

# Frontend shell
kubectl exec -it deployment/todo-chatbot-frontend -- /bin/bash
```

### Database Access
```bash
# Access backend pod
kubectl exec -it deployment/todo-chatbot-backend -- /bin/bash

# Check database file
ls -la /app/todo_app.db

# Use sqlite3 (if installed)
sqlite3 /app/todo_app.db ".tables"
```

## Environment Variables

### Backend Environment Variables
- `DATABASE_URL`: `sqlite:///./todo_app.db`
- `ENVIRONMENT`: `production`
- `PORT`: `8000`
- `BETTER_AUTH_SECRET`: From Secret
- `COHERE_API_KEY`: From Secret

### Frontend Environment Variables
- `NEXT_PUBLIC_TASK_API_BASE_URL`: `http://todo-chatbot-backend-svc:8000`
- `NEXT_PUBLIC_CHAT_API_BASE_URL`: `http://todo-chatbot-backend-svc:8000`
- `NEXT_PUBLIC_BETTER_AUTH_SECRET`: Your secret

## Scaling

### Scale Backend
```bash
kubectl scale deployment todo-chatbot-backend --replicas=3
```

### Scale Frontend
```bash
kubectl scale deployment todo-chatbot-frontend --replicas=3
```

## Cleanup

### Uninstall Deployment
```bash
helm uninstall todo-chatbot
```

### Delete Minikube
```bash
minikube delete
```

## Troubleshooting

### Common Issues

1. **Pods not starting**:
   ```bash
   kubectl describe pods
   kubectl logs <pod-name>
   ```

2. **Database not accessible**:
   - Check PVC status: `kubectl get pvc`
   - Check volume mounts in deployment

3. **Service not reachable**:
   - Check service endpoints: `kubectl get endpoints`
   - Verify service ports: `kubectl get svc`

4. **Image pull errors**:
   - Ensure images are built with Minikube Docker environment
   - Check `eval $(minikube docker-env)`

### Debug Commands
```bash
# Check all resources
kubectl get all

# Check events
kubectl get events --sort-by=.metadata.creationTimestamp

# Describe deployment
kubectl describe deployment todo-chatbot-backend

# Port forward for debugging
kubectl port-forward deployment/todo-chatbot-backend 8000:8000
kubectl port-forward deployment/todo-chatbot-frontend 3000:3000
```

## Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Backend       │    │   SQLite DB    │
│   (Next.js)     │────│   (FastAPI)     │────│   (PVC)        │
│   Service       │    │   Service       │    │   Storage      │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
                          ┌──────────────┐
                          │   Minikube   │
                          │   Cluster   │
                          └──────────────┘
```

## Security Notes

- SQLite database is stored in PersistentVolumeClaim
- Secrets are managed via Kubernetes Secrets
- Better Auth and Cohere API keys should be set as secrets
- For production, consider using HTTPS and proper authentication

## Performance Considerations

- SQLite is suitable for single-node deployments
- For high concurrency, consider PostgreSQL
- PVC provides data persistence across pod restarts
- Single replica setup is sufficient for development

## Monitoring

- Use Minikube dashboard for resource monitoring
- Check pod resource usage with `kubectl top pods`
- Monitor logs for application errors
- Health checks are configured at `/health` endpoints