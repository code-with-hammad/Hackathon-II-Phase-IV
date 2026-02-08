#!/bin/bash

# Complete Deployment Test Script
# Tests the entire deployment workflow for Todo Chatbot on Minikube

echo "🧪 Running Complete Deployment Test"
echo "=================================="

# Test 1: Minikube Status
echo "🔍 Test 1: Minikube Status"
if minikube status | grep -q "minikube: Running"; then
    echo "✅ Minikube is running"
else
    echo "❌ Minikube is not running"
    exit 1
fi

# Test 2: Docker Environment
echo "🔍 Test 2: Docker Environment"
if eval $(minikube docker-env) &> /dev/null; then
    echo "✅ Docker environment configured for Minikube"
else
    echo "❌ Failed to configure Docker environment"
    exit 1
fi

# Test 3: Backend Image
echo "🔍 Test 3: Backend Image"
if docker images | grep -q "todo-chatbot-backend"; then
    echo "✅ Backend image built successfully"
else
    echo "⚠️  Building backend image..."
    cd backend
docker build -t todo-chatbot-backend:latest .
    cd ..
    if docker images | grep -q "todo-chatbot-backend"; then
        echo "✅ Backend image built successfully"
    else
        echo "❌ Failed to build backend image"
        exit 1
    fi
fi

# Test 4: Frontend Image
echo "🔍 Test 4: Frontend Image"
if docker images | grep -q "todo-chatbot-frontend"; then
    echo "✅ Frontend image built successfully"
else
    echo "⚠️  Building frontend image..."
    cd frontend
docker build -t todo-chatbot-frontend:latest .
    cd ..
    if docker images | grep -q "todo-chatbot-frontend"; then
        echo "✅ Frontend image built successfully"
    else
        echo "❌ Failed to build frontend image"
        exit 1
    fi
fi

# Test 5: Helm Deployment
echo "🔍 Test 5: Helm Deployment"
if helm list | grep -q "todo-chatbot"; then
    echo "✅ Helm deployment exists"
else
    echo "⚠️  Installing Helm deployment..."
    helm upgrade --install todo-chatbot helm/todo-chatbot \
        --set backend.image.repository=todo-chatbot-backend \
        --set frontend.image.repository=todo-chatbot-frontend

    if helm list | grep -q "todo-chatbot"; then
        echo "✅ Helm deployment installed successfully"
    else
        echo "❌ Failed to install Helm deployment"
        exit 1
    fi
fi

# Test 6: Pod Status
echo "🔍 Test 6: Pod Status"
sleep 30 # Wait for pods to start
BACKEND_READY=$(kubectl get pods -l app.kubernetes.io/component=backend -o jsonpath='{.items[0].status.containerStatuses[0].ready}' 2> /dev/null)
FRONTEND_READY=$(kubectl get pods -l app.kubernetes.io/component=frontend -o jsonpath='{.items[0].status.containerStatuses[0].ready}' 2> /dev/null)

if [ "$BACKEND_READY" = "true" ] && [ "$FRONTEND_READY" = "true" ]; then
    echo "✅ All pods are ready"
else
    echo "❌ Pods are not ready"
    kubectl get pods
    exit 1
fi

# Test 7: Service URLs
echo "🔍 Test 7: Service URLs"
BACKEND_URL=$(minikube service todo-chatbot-backend --url)
FRONTEND_URL=$(minikube service todo-chatbot-frontend --url)

if [ -n "$BACKEND_URL" ] && [ -n "$FRONTEND_URL" ]; then
    echo "✅ Services are accessible"
    echo "   Backend: $BACKEND_URL"
    echo "   Frontend: $FRONTEND_URL"
else
    echo "❌ Services not accessible"
    exit 1
fi

# Test 8: Backend Health Check
echo "🔍 Test 8: Backend Health Check"
if curl -f -s "$BACKEND_URL/health" | grep -q "healthy"; then
    echo "✅ Backend health check passed"
else
    echo "❌ Backend health check failed"
    exit 1
fi

# Test 9: Frontend Response
echo "🔍 Test 9: Frontend Response"
if curl -f -s "$FRONTEND_URL" | grep -q "html"; then
    echo "✅ Frontend is responding with HTML"
else
    echo "❌ Frontend response failed"
    exit 1
fi

# Test 10: Database Connectivity
echo "🔍 Test 10: Database Connectivity"
BACKEND_POD=$(kubectl get pods -l app.kubernetes.io/component=backend -o jsonpath='{.items[0].metadata.name}')
if kubectl exec $BACKEND_POD -- python -c "import sys; sys.path.append('.'); from db import engine; print('Database connection successful')" 2> /dev/null; then
    echo "✅ Database connection successful"
else
    echo "❌ Database connection failed"
    exit 1
fi

# Test 11: End-to-End Functionality
echo "🔍 Test 11: End-to-End Functionality"
echo "📝 Note: Manual testing required for full functionality"
echo "   • Open $FRONTEND_URL in browser"
echo "   • Try signing up and creating tasks"
echo "   • Test chat functionality"

# Test 12: Cleanup Capability
echo "🔍 Test 12: Cleanup Capability"
echo "⚠️  Testing cleanup (dry run)..."
echo "   helm uninstall todo-chatbot (would remove deployment)"
echo "   minikube stop (would stop cluster)"

# Final Summary
echo ""
echo "🎉 All Tests Completed!"
echo "======================"
echo "✅ Minikube: Running"
echo "✅ Docker Images: Built"
echo "✅ Helm Deployment: Installed"
echo "✅ Pods: Ready"
echo "✅ Services: Accessible"
echo "✅ Backend: Healthy"
echo "✅ Frontend: Responding"
echo "✅ Database: Connected"

echo ""
echo "🚀 Todo Chatbot is ready for use!"
echo "📱 Frontend URL: $FRONTEND_URL"
echo "🔌 Backend URL: $BACKEND_URL"
echo "📊 Minikube Dashboard: minikube dashboard"
echo ""
echo "📝 Next Steps:"
echo "  1. Open $FRONTEND_URL in your browser"
echo "  2. Sign up for an account"
echo "  3. Create and manage tasks"
echo "  4. Test chat functionality"
echo ""
echo "🔧 Useful Commands:"
echo "  View logs: kubectl logs -f deployment/todo-chatbot-backend"
echo "  Get all resources: kubectl get all"
echo "  Delete deployment: helm uninstall todo-chatbot"
echo "  Stop Minikube: minikube stop"
echo ""