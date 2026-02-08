# Todo Chatbot Helm Chart

This Helm chart deploys the Todo Chatbot application on Kubernetes, consisting of a Next.js frontend and a FastAPI backend.

## Prerequisites

- Kubernetes 1.19+
- Helm 3.0+

## Installing the Chart

To install the chart with the release name `my-todo-chatbot`:

```bash
helm install my-todo-chatbot .
```

## Uninstalling the Chart

To uninstall the `my-todo-chatbot` deployment:

```bash
helm delete my-todo-chatbot
```

## Configuration

The following table lists the configurable parameters of the todo-chatbot chart and their default values.

### Backend Configuration

| Parameter                      | Description                                     | Default                          |
| ------------------------------ | ----------------------------------------------- | -------------------------------- |
| `backend.image.repository`     | Backend image repository                        | `todo-chatbot-backend`          |
| `backend.image.tag`            | Backend image tag                               | `latest`                         |
| `backend.image.pullPolicy`     | Backend image pull policy                       | `IfNotPresent`                   |
| `backend.service.type`         | Backend service type                            | `ClusterIP`                      |
| `backend.service.port`         | Backend service port                            | `8000`                           |
| `backend.replicaCount`         | Number of backend pods to run                   | `1`                              |
| `backend.resources`            | CPU/Memory resource requests/limits for backend | See `values.yaml`               |
| `backend.autoscaling.enabled`  | Enable backend autoscaling                      | `false`                          |
| `backend.autoscaling.minReplicas` | Minimum number of backend replicas           | `1`                              |
| `backend.autoscaling.maxReplicas` | Maximum number of backend replicas           | `10`                             |

### Frontend Configuration

| Parameter                      | Description                                     | Default                          |
| ------------------------------ | ----------------------------------------------- | -------------------------------- |
| `frontend.image.repository`    | Frontend image repository                       | `todo-chatbot-frontend`         |
| `frontend.image.tag`           | Frontend image tag                              | `latest`                         |
| `frontend.image.pullPolicy`    | Frontend image pull policy                      | `IfNotPresent`                   |
| `frontend.service.type`        | Frontend service type                           | `ClusterIP`                      |
| `frontend.service.port`        | Frontend service port                           | `3000`                           |
| `frontend.replicaCount`        | Number of frontend pods to run                  | `1`                              |
| `frontend.resources`           | CPU/Memory resource requests/limits for frontend| See `values.yaml`               |
| `frontend.autoscaling.enabled` | Enable frontend autoscaling                     | `false`                          |
| `frontend.autoscaling.minReplicas` | Minimum number of frontend replicas         | `1`                              |
| `frontend.autoscaling.maxReplicas` | Maximum number of frontend replicas         | `10`                             |

### Persistence Configuration

| Parameter                      | Description                                     | Default                          |
| ------------------------------ | ----------------------------------------------- | -------------------------------- |
| `persistence.enabled`          | Enable persistence for database                 | `false`                          |
| `persistence.size`             | Size of persistent volume                       | `1Gi`                            |
| `persistence.accessModes`      | Access modes for persistent volume              | `[ReadWriteOnce]`                |

### Ingress Configuration

| Parameter                      | Description                                     | Default                          |
| ------------------------------ | ----------------------------------------------- | -------------------------------- |
| `ingress.enabled`              | Enable ingress                                  | `false`                          |
| `ingress.className`            | Ingress class name                              | `""`                             |
| `ingress.hosts[0].host`        | Hostname for ingress                            | `chart-example.local`            |
| `ingress.hosts[0].paths[0].path` | Path for ingress                              | `/`                              |
| `ingress.hosts[0].paths[0].pathType` | Path type for ingress                       | `ImplementationSpecific`         |

## Scaling

The chart supports both manual scaling and horizontal pod autoscaling:

1. **Manual Scaling**: Adjust the `replicaCount` values in `values.yaml`
2. **Autoscaling**: Enable the `autoscaling.enabled` flag and configure the parameters

## Security

Sensitive configuration values are stored in Kubernetes Secrets. Update the `secrets` section in `values.yaml` with your actual secret values before deployment.

## Contributing

Feel free to contribute to this Helm chart by submitting issues or pull requests.