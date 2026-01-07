"""
Load Testing with Locust
Tests the e-commerce sample API under various loads

Run: locust -f locustfile.py --host http://localhost:8001
"""

from locust import HttpUser, task, between
import random


class EcommerceUser(HttpUser):
    """Simulates user behavior on e-commerce API"""
    
    wait_time = between(1, 3)  # Wait 1-3 seconds between requests
    
    @task(5)  # Weight: 5 (most common)
    def list_products(self):
        """List products"""
        skip = random.randint(0, 100)
        self.client.get(f"/api/products?skip={skip}&limit=20")
    
    @task(3)  # Weight: 3
    def get_product(self):
        """Get single product"""
        product_id = random.randint(1, 1000)
        self.client.get(f"/api/products/{product_id}")
    
    @task(2)  # Weight: 2
    def search_products(self):
        """Search products"""
        query = random.choice(['product', 'test', 'item', 'sample'])
        self.client.get(f"/api/products/search?q={query}")
    
    @task(1)  # Weight: 1 (less common)
    def create_order(self):
        """Create order"""
        data = {
            "product_ids": [random.randint(1, 100) for _ in range(random.randint(1, 5))],
            "user_id": random.randint(1, 100)
        }
        self.client.post("/api/orders", json=data)
    
    @task(2)
    def get_user_orders(self):
        """Get user orders"""
        user_id = random.randint(1, 100)
        self.client.get(f"/api/orders/user/{user_id}")
    
    @task(1)
    def get_user(self):
        """Get user"""
        user_id = random.randint(1, 100)
        self.client.get(f"/api/users/{user_id}")


class CodeDNABackendUser(HttpUser):
    """Simulates requests to CodeDNA backend"""
    
    wait_time = between(2, 5)
    
    @task(10)
    def health_check(self):
        """Health check"""
        self.client.get("/health")
    
    @task(5)
    def list_projects(self):
        """List projects"""
        self.client.get("/api/v1/projects")
    
    @task(1)
    def get_metrics(self):
        """Get current metrics"""
        self.client.get("/api/v1/metrics/current?service_name=test-api")


# Configuration for different load scenarios
class LightLoad(EcommerceUser):
    """Light load: 10 users"""
    wait_time = between(2, 5)


class MediumLoad(EcommerceUser):
    """Medium load: 50 users"""
    wait_time = between(1, 3)


class HeavyLoad(EcommerceUser):
    """Heavy load: 100+ users"""
    wait_time = between(0.5, 2)

