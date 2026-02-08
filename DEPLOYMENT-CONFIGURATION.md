# Kubernetes Minikube Deployment Configuration for Todo Chatbot (SQLite)

## Overview

This configuration provides a complete Kubernetes deployment for the Todo Chatbot application using SQLite as the database, optimized for Minikube development environment.

## Key Features

- ✅ SQLite database with persistent storage
- ✅ Kubernetes Services for service discovery
- ✅ Helm chart for easy deployment
- ✅ Docker images for containerization
- ✅ Health checks and monitoring
- ✅ Environment-specific configurations

## File Structure

```
Phase-iV Local Deployment/
├── helm/
│   └── todo-chatbot/
│       ├── templates/
│       │   ├── backend-deployment.yaml
│       │   ├── frontend-deployment.yaml
│       │   ├── backend-service.yaml
│       │   ├── frontend-service.yaml
│       │   ├── configmap.yaml
│       │   ├── pvc.yaml
│       │   └── secret.yaml
│       ├── Chart.yaml
│       └── values.yaml
├── backend/
│   └── Dockerfile
├── frontend/
│   └── Dockerfile
├── deploy-minikube.sh
├── health-check.sh
├── test-deployment.sh
├── .env.minikube.template
└── README-MINIKUBE.md
```

## Deployment Configuration Changes

### 1. Backend Deployment (Updated)

**File**: `helm/todo-chatbot/templates/backend-deployment.yaml`

**Changes Made**:
- Added volume mounts for SQLite database persistence
- Configured PersistentVolumeClaim for data storage
- Updated environment variables for SQLite configuration

**Key Configuration**:
```yaml
volumeMounts:
  - name: database-storage
    mountPath: /app
volumes:
  - name: database-storage
    persistentVolumeClaim:
      claimName: {{ include "todo-chatbot.fullname" . }}-database-pvc
```

### 2. ConfigMap (Updated)

**File**: `helm/todo-chatbot/templates/configmap.yaml`

**Changes Made**:
- Changed database_url from PostgreSQL to SQLite
- Updated to use SQLite file path

**Updated Configuration**:
```yaml
database_url: "sqlite:///./todo_app.db"
```

### 3. Values.yaml (Updated)

**File**: `helm/todo-chatbot/values.yaml`

**Changes Made**:
- Enabled persistence: `persistence.enabled: true`
- Set PVC size to 1Gi
- Updated resource allocations

**Key Configuration**:
```yaml
persistence:
  enabled: true
  size: 1Gi
  accessModes:
    - ReadWriteOnce
```

### 4. Frontend API Configuration (Updated)

**File**: `frontend/src/lib/api.ts`

**Changes Made**:
- Updated API base URL to use Kubernetes service name
- Configured for service discovery in Minikube

**Updated Configuration**:
```typescript
const taskBaseURL = process.env.NEXT_PUBLIC_TASK_API_BASE_URL ||
  'http://{{ include "todo-chatbot.backend.fullname" . }}-backend-svc:{{ .Values.backend.service.port }}';
```

## Environment Variables

### Backend Environment Variables
```bash
DATABASE_URL=sqlite:///./todo_app.db
ENVIRONMENT=production
PORT=8000
BETTER_AUTH_SECRET=your-secret-key
COHERE_API_KEY=your-cohere-key
```

### Frontend Environment Variables
```bash
NEXT_PUBLIC_TASK_API_BASE_URL=http://todo-chatbot-backend-svc:8000
NEXT_PUBLIC_CHAT_API_BASE_URL=http://todo-chatbot-backend-svc:8000
NEXT_PUBLIC_BETTER_AUTH_SECRET=your-secret-key
```

## Deployment Scripts

### 1. deploy-minikube.sh
**Purpose**: Complete deployment automation
**Features**:
- Checks and starts Minikube if needed
- Builds Docker images
- Deploys Helm chart
- Provides service URLs
- Opens Minikube dashboard

### 2. health-check.sh
**Purpose**: Verify deployment health
**Checks**:
- Minikube status
- Pod readiness
- Service availability
- Backend health endpoint
- Database connectivity

### 3. test-deployment.sh
**Purpose**: Comprehensive deployment testing
**Tests**:
- All deployment components
- Image building
- Service connectivity
- End-to-end functionality

## Usage Instructions

### Quick Deployment
```bash
# 1. Navigate to project
cd Phase-iV Local Deployment

# 2. Run deployment script
./deploy-minikube.sh

# 3. Access application
# Frontend URL: (displayed by script)
# Backend URL: (displayed by script)
```

### Manual Deployment
```bash
# 1. Start Minikube
minikube start --memory=4096 --cpus=2

# 2. Enable addons
minikube addons enable ingress
minikube addons enable metrics-server

# 3. Build images
eval $(minikube docker-env)
cd backend && docker build -t todo-chatbot-backend:latest . && cd ..
cd frontend && docker build -t todo-chatbot-frontend:latest . && cd ..

# 4. Deploy Helm
helm upgrade --install todo-chatbot helm/todo-chatbot \
  --set backend.image.repository=todo-chatbot-backend \
  --set frontend.image.repository=todo-chatbot-frontend

# 5. Verify deployment
kubectl get all
minikube service todo-chatbot-frontend --url
```

## Service Discovery

### Backend Service
- **Name**: `todo-chatbot-backend-svc`
- **Port**: `8000`
- **Access**: `http://todo-chatbot-backend-svc:8000`

### Frontend Service
- **Name**: `todo-chatbot-frontend-svc`
- **Port**: `3000`
- **Access**: `http://todo-chatbot-frontend-svc:3000`

## Database Configuration

### SQLite Setup
- **Database File**: `/app/todo_app.db`
- **Storage**: PersistentVolumeClaim (1Gi)
- **Location**: Mounted at `/app` in backend container

### Persistence
- **Access Mode**: ReadWriteOnce
- **Storage Class**: Default
- **Data Retention**: Persistent across pod restarts

## Health Checks

### Backend Health
- **Endpoint**: `/health`
- **Method**: GET
- **Purpose**: Verify backend service health

### Pod Health
- **Liveness Probe**: `/health` on port 8000
- **Readiness Probe**: `/health` on port 8000
- **Initial Delay**: 30 seconds

## Scaling

### Backend Scaling
```bash
# Scale to 3 replicas
kubectl scale deployment todo-chatbot-backend --replicas=3

# Auto-scaling (if enabled in values.yaml)
# kubectl autoscale deployment todo-chatbot-backend --min=1 --max=10 --cpu-percent=80
```

### Frontend Scaling
```bash
# Scale to 3 replicas
kubectl scale deployment todo-chatbot-frontend --replicas=3
```

## Monitoring

### Resource Usage
```bash
# View pod resource usage
kubectl top pods

# View node resource usage
kubectl top nodes

# View system metrics
minikube addons enable metrics-server
```

### Logs
```bash
# Backend logs
kubectl logs -f deployment/todo-chatbot-backend

# Frontend logs
kubectl logs -f deployment/todo-chatbot-frontend
```

## Troubleshooting

### Common Issues

1. **Pods not starting**:
   ```bash
   kubectl describe pods
   kubectl logs <pod-name>
   ```

2. **Database not accessible**:
   ```bash
   kubectl exec -it deployment/todo-chatbot-backend -- ls -la /app/todo_app.db
   kubectl get pvc
   ```

3. **Service not reachable**:
   ```bash
   kubectl get svc
   kubectl get endpoints
   ```

4. **Image pull errors**:
   ```bash
   eval $(minikube docker-env)
docker images
   ```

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

## Security Considerations

### Secrets Management
- Better Auth secret stored in Kubernetes Secret
- Cohere API key stored in Kubernetes Secret
- Environment variables injected via Secret references

### Network Security
- Services use ClusterIP (internal only)
- No external exposure by default
- Ingress can be enabled for external access

## Performance Optimization

### Resource Allocation
- Backend: 500m CPU, 512Mi memory
- Frontend: 300m CPU, 256Mi memory
- SQLite: Optimized for single-node deployment

### Scaling Strategy
- Single replica for development
- Horizontal Pod Autoscaler available
- Resource limits prevent resource exhaustion

## Cleanup

### Remove Deployment
```bash
# Remove Helm deployment
helm uninstall todo-chatbot

# Stop Minikube
minikube stop

# Delete Minikube (complete removal)
minikube delete
```

### Remove Data
```bash
# Delete PersistentVolumeClaim
kubectl delete pvc todo-chatbot-database-pvc

# Delete all resources
kubectl delete all -l app.kubernetes.io/name=todo-chatbot
```

## Next Steps

1. **Customize Configuration**:
   - Update `helm/todo-chatbot/values.yaml` for production
   - Modify resource limits as needed
   - Configure ingress for external access

2. **Add Monitoring**:
   - Enable Prometheus and Grafana
   - Configure logging aggregation
   - Set up alerting rules

3. **Production Readiness**:
   - Add SSL/TLS certificates
   - Configure backup strategies
   - Implement disaster recovery procedures

4. **CI/CD Integration**:
   - Add automated testing
   - Configure deployment pipelines
   - Implement blue-green deployments

## Support

For issues and questions:
1. Check Minikube status: `minikube status`
2. Verify pod health: `kubectl get pods`
3. Check service connectivity: `minikube service todo-chatbot-frontend --url`
4. Review logs: `kubectl logs deployment/todo-chatbot-backend`
5. Consult the comprehensive README: `README-MINIKUBE.md`