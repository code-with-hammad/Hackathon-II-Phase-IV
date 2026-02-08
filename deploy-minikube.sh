#!/bin/bash

# Minikube SQLite Deployment Script

echo "🚀 Deploying Todo Chatbot to Minikube with SQLite..."

# Check if Minikube is running
echo "🔍 Checking if Minikube is running..."
if ! minikube status | grep -q "minikube: Running"; then
    echo "⚠️  Minikube is not running. Starting Minikube..."
    minikube start --memory=4096 --cpus=2
fi

# Enable addons
echo "🔧 Enabling required addons..."
minikube addons enable ingress
minikube addons enable metrics-server

# Build Docker images
echo "🐳 Building Docker images..."
eval $(minikube docker-env)

# Build backend image
echo "🐳 Building backend image..."
cd backend
docker build -t todo-chatbot-backend:latest .
cd ..

# Build frontend image
echo "🐳 Building frontend image..."
cd frontend
docker build -t todo-chatbot-frontend:latest .
cd ..

# Deploy to Kubernetes
echo "⚙️  Deploying to Kubernetes..."
helm upgrade --install todo-chatbot helm/todo-chatbot --set backend.image.repository=todo-chatbot-backend --set frontend.image.repository=todo-chatbot-frontend

# Wait for deployment
echo "⏳ Waiting for deployment to be ready..."
sleep 30

# Check deployment status
echo "📊 Checking deployment status..."
kubectl get pods

# Get service URLs
echo "🌐 Getting service URLs..."
echo "📱 Frontend URL: $(minikube service todo-chatbot-frontend --url)"
echo "🔌 Backend URL: $(minikube service todo-chatbot-backend --url)"

echo "✅ Deployment completed!"
echo "🎉 Todo Chatbot is now running on Minikube with SQLite database."
echo "💡 Access the frontend at: $(minikube service todo-chatbot-frontend --url)"
echo "🔍 Backend health check: $(minikube service todo-chatbot-backend --url)/health"
echo ""
echo "📝 Useful commands:"
echo "  • View logs: kubectl logs -f deployment/todo-chatbot-backend"
echo "  • Get all resources: kubectl get all"
echo "  • Delete deployment: helm uninstall todo-chatbot"
echo "  • Stop Minikube: minikube stop"
echo "  • Delete Minikube: minikube delete"

# Show Minikube dashboard
echo "📊 Opening Minikube dashboard..."
minikube dashboard &

echo "🎉 Deployment complete! 🎉"
echo "📱 Access your Todo Chatbot at: $(minikube service todo-chatbot-frontend --url)"
echo "🔍 Backend health: $(minikube service todo-chatbot-backend --url)/health"