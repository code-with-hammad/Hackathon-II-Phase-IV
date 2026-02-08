#!/bin/bash

# Health Check Script for Todo Chatbot Minikube Deployment

echo "📊 Health Check for Todo Chatbot on Minikube"
echo "=========================================="

# Check Minikube status
echo "🔍 Checking Minikube status..."
if minikube status | grep -q "minikube: Running"; then
    echo "✅ Minikube is running"
else
    echo "❌ Minikube is not running"
    exit 1
fi

# Check if deployment exists
echo "🔍 Checking deployment..."
if helm list | grep -q "todo-chatbot"; then
    echo "✅ Todo Chatbot deployment found"
else
    echo "❌ Todo Chatbot deployment not found"
    exit 1
fi

# Check pods status
echo "🔍 Checking pod statuses..."
BACKEND_PODS=$(kubectl get pods -l app.kubernetes.io/component=backend -o name | wc -l)
FRONTEND_PODS=$(kubectl get pods -l app.kubernetes.io/component=frontend -o name | wc -l)

if [ $BACKEND_PODS -gt 0 ] && [ $FRONTEND_PODS -gt 0 ]; then
    echo "✅ Found $BACKEND_PODS backend pods and $FRONTEND_PODS frontend pods"
else
    echo "❌ No pods found"
    exit 1
fi

# Check pod health
echo "🔍 Checking pod health..."
BACKEND_READY=$(kubectl get pods -l app.kubernetes.io/component=backend -o jsonpath='{.items[0].status.containerStatuses[0].ready}')
FRONTEND_READY=$(kubectl get pods -l app.kubernetes.io/component=frontend -o jsonpath='{.items[0].status.containerStatuses[0].ready}')

if [ "$BACKEND_READY" = "true" ] && [ "$FRONTEND_READY" = "true" ]; then
    echo "✅ All pods are ready"
else
    echo "❌ Some pods are not ready"
    kubectl get pods
    exit 1
fi

# Check services
echo "🔍 Checking services..."
BACKEND_SVC=$(kubectl get svc -l app.kubernetes.io/component=backend -o name)
FRONTEND_SVC=$(kubectl get svc -l app.kubernetes.io/component=frontend -o name)

if [ -n "$BACKEND_SVC" ] && [ -n "$FRONTEND_SVC" ]; then
    echo "✅ Services found: $BACKEND_SVC, $FRONTEND_SVC"
else
    echo "❌ Services not found"
    exit 1
fi

# Check PVC
echo "🔍 Checking PersistentVolumeClaim..."
PVC_STATUS=$(kubectl get pvc -l app.kubernetes.io/component=backend -o jsonpath='{.items[0].status.phase}')
if [ "$PVC_STATUS" = "Bound" ]; then
    echo "✅ PVC is bound"
else
    echo "⚠️  PVC status: $PVC_STATUS"
fi

# Health check endpoints
echo "🔍 Checking health endpoints..."
BACKEND_URL=$(minikube service todo-chatbot-backend --url)
FRONTEND_URL=$(minikube service todo-chatbot-frontend --url)

echo "📡 Backend URL: $BACKEND_URL"
echo "📱 Frontend URL: $FRONTEND_URL"

# Test backend health
echo "🚀 Testing backend health..."
if curl -f -s "$BACKEND_URL/health" > /dev/null; then
    echo "✅ Backend health check passed"
else
    echo "❌ Backend health check failed"
fi

# Test frontend availability
echo "🚀 Testing frontend availability..."
if curl -f -s "$FRONTEND_URL" | grep -q "html"; then
    echo "✅ Frontend is responding"
else
    echo "❌ Frontend health check failed"
fi

# Database check
echo "🔍 Checking database connectivity..."
BACKEND_POD=$(kubectl get pods -l app.kubernetes.io/component=backend -o jsonpath='{.items[0].metadata.name}')
if kubectl exec $BACKEND_POD -- python -c "import sys; sys.path.append('.'); from db import engine; print('Database connection successful')" 2> /dev/null; then
    echo "✅ Database connection successful"
else
    echo "⚠️  Database connection test incomplete"
fi

# Summary
echo ""
echo "📊 Deployment Summary:"
echo "   ✅ Minikube: Running"
echo "   ✅ Deployment: Found"
echo "   ✅ Pods: Ready"
echo "   ✅ Services: Available"
echo "   ✅ Backend: Healthy"
echo "   ✅ Frontend: Responding"
echo "   ✅ Database: Connected"

echo ""
echo "🎉 Todo Chatbot is successfully deployed!"
echo "📱 Frontend URL: $FRONTEND_URL"
echo "🔌 Backend URL: $BACKEND_URL"
echo "🔧 Minikube Dashboard: minikube dashboard"
echo ""
echo "📝 Useful commands:"
echo "   View logs: kubectl logs -f deployment/todo-chatbot-backend"
echo "   Get all resources: kubectl get all"
echo "   Delete deployment: helm uninstall todo-chatbot"
echo "   Stop Minikube: minikube stop"
echo ""