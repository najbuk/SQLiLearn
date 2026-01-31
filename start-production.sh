#!/bin/bash
# SQLiLearn - Production Deployment Script
# Automatically starts all containers and enables Docker mode

echo "========================================"
echo "   SQLiLearn - Production Deployment"
echo "========================================"
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ ERROR: Docker is not installed!"
    echo "Please install Docker Desktop from: https://www.docker.com/products/docker-desktop"
    exit 1
fi

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ ERROR: Docker is not running!"
    echo "Please start Docker Desktop and try again."
    exit 1
fi

echo "✅ Docker is running"
echo ""

# Check if containers are already running
if docker-compose ps | grep -q "Up"; then
    echo "⚠️  Containers are already running."
    echo ""
    echo "Options:"
    echo "  1. Restart containers"
    echo "  2. View logs"
    echo "  3. Stop containers"
    echo "  4. Continue without changes"
    echo ""
    read -p "Enter choice (1-4): " choice
    
    case $choice in
        1)
            echo "🔄 Restarting containers..."
            docker-compose restart
            ;;
        2)
            echo "📋 Viewing logs (Ctrl+C to exit)..."
            docker-compose logs -f
            exit 0
            ;;
        3)
            echo "🛑 Stopping containers..."
            docker-compose down
            echo "✅ Containers stopped"
            exit 0
            ;;
        4)
            echo "▶️  Continuing..."
            ;;
        *)
            echo "Invalid choice"
            exit 1
            ;;
    esac
else
    # Start containers
    echo "🚀 Starting SQLiLearn platform..."
    echo "This may take 2-3 minutes on first run..."
    echo ""
    
    docker-compose up -d --build
    
    if [ $? -eq 0 ]; then
        echo ""
        echo "========================================"
        echo "   ✅ SUCCESS! SQLiLearn is running"
        echo "========================================"
        echo ""
        echo "📊 Container Status:"
        docker-compose ps
        echo ""
        echo "🌐 Access the platform:"
        echo "   → http://localhost:5000"
        echo ""
        echo "🐳 Docker Mode: ENABLED by default"
        echo "   All Labs 1-5 use real MySQL databases"
        echo ""
        echo "📝 Useful commands:"
        echo "   View logs:    docker-compose logs -f"
        echo "   Stop:         docker-compose down"
        echo "   Restart:      docker-compose restart"
        echo ""
        echo "⏳ Wait 30 seconds for databases to initialize..."
        echo ""
        
        # Wait for health checks
        echo "🔍 Checking database health..."
        sleep 10
        
        healthy=0
        max_attempts=12
        attempt=0
        
        while [ $healthy -lt 5 ] && [ $attempt -lt $max_attempts ]; do
            healthy=$(docker-compose ps | grep -c "healthy")
            attempt=$((attempt + 1))
            echo "   Attempt $attempt/$max_attempts: $healthy/5 databases ready"
            
            if [ $healthy -eq 5 ]; then
                break
            fi
            
            sleep 5
        done
        
        if [ $healthy -eq 5 ]; then
            echo ""
            echo "✅ All databases are healthy and ready!"
            echo ""
            echo "🎉 You can now access the platform:"
            echo "   👉 http://localhost:5000"
            echo ""
            echo "📚 Labs 1-10 automatically use Docker mode (real MySQL)"
            echo ""
        else
            echo ""
            echo "⚠️  Some databases are still initializing..."
            echo "Please wait another minute and refresh the page."
            echo ""
        fi
        
    else
        echo ""
        echo "❌ Failed to start containers"
        echo "Check logs with: docker-compose logs"
        exit 1
    fi
fi
