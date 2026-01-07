#!/bin/bash

# Heavy Load Generator for E-Commerce API
# Generates 50-100 requests per second to stress test configurations

echo "🔥 Starting HEAVY load generation..."
echo "Target: 50-100 req/s"
echo "Press Ctrl+C to stop"
echo ""

# Function to generate requests
generate_load() {
    while true; do
        # Burst of 10 requests every 0.1 seconds = ~100 req/s
        for i in {1..10}; do
            curl -s 'http://localhost:8001/api/products' > /dev/null 2>&1 &
            curl -s 'http://localhost:8001/api/products/1' > /dev/null 2>&1 &
            curl -s 'http://localhost:8001/api/products/search?q=test' > /dev/null 2>&1 &
            curl -s 'http://localhost:8001/api/users/1' > /dev/null 2>&1 &
            curl -s 'http://localhost:8001/api/orders' > /dev/null 2>&1 &
        done
        sleep 0.5  # 50 requests every 0.5s = 100 req/s
    done
}

# Run load generator
generate_load


