"""
Flipkart-Style E-Commerce Load Test
Models real e-commerce traffic patterns at scale

Usage:
  # Light load (100 concurrent users, ~200 req/s)
  locust -f flipkart_load_test.py --host http://localhost:8001 --users 100 --spawn-rate 10

  # Peak load (500 concurrent users, ~1000 req/s) 
  locust -f flipkart_load_test.py --host http://localhost:8001 --users 500 --spawn-rate 50

  # Big Billion Day sale (1000+ concurrent users)
  locust -f flipkart_load_test.py --host http://localhost:8001 --users 1000 --spawn-rate 100
"""

from locust import HttpUser, task, between, events
import random
import logging

# Suppress verbose logs
logging.getLogger("locust").setLevel(logging.WARNING)


class FlipkartCustomer(HttpUser):
    """
    Simulates realistic Flipkart customer behavior
    
    🔥 Big Billion Day Traffic Distribution:
    - 40% Product browsing (listing)
    - 20% Product details (with heavy queries)
    - 15% Search (CPU intensive)
    - 10% Recommendations (MOST expensive!)
    - 10% Orders (transaction heavy)
    - 5% User order history (N+1 problem!)
    """
    
    # Wait 0.01-0.1 seconds between actions (INSANE Big Billion Day PEAK traffic!)
    wait_time = between(0.01, 0.1)
    
    def on_start(self):
        """Initialize user session"""
        self.user_id = random.randint(1, 100)
        self.viewed_products = []
    
    @task(40)  # 40% of traffic - Product browsing (now with heavy queries!)
    def browse_products(self):
        """Browse product catalog with complex queries"""
        # Random pagination
        skip = random.randint(0, 50) * 20
        with self.client.get(
            f"/api/products?skip={skip}&limit=20",
            name="/api/products [browse]",
            catch_response=True
        ) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Got {response.status_code}")
    
    @task(20)  # 20% of traffic - View specific products (now with enriched data!)
    def view_product_details(self):
        """View individual product with related products, reviews, inventory"""
        product_id = random.randint(1, 1000)
        self.viewed_products.append(product_id)
        
        with self.client.get(
            f"/api/products/{product_id}",
            name="/api/products/[id] [HEAVY]",
            catch_response=True
        ) as response:
            if response.status_code == 200:
                response.success()
            elif response.status_code == 404:
                response.success()  # Not found is ok
            else:
                response.failure(f"Got {response.status_code}")
    
    @task(20)  # 20% of traffic - Search
    def search_products(self):
        """Search for products"""
        queries = ['phone', 'laptop', 'shoes', 'watch', 'camera', 'headphones']
        query = random.choice(queries)
        
        with self.client.get(
            f"/api/products/search?q={query}",
            name="/api/products/search",
            catch_response=True
        ) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Got {response.status_code}")
    
    @task(15)  # 15% of traffic - Place orders
    def create_order(self):
        """Create an order (heavier operation)"""
        # Order 1-3 products
        num_products = random.randint(1, 3)
        product_ids = [random.randint(1, 1000) for _ in range(num_products)]
        
        with self.client.post(
            "/api/orders",
            json={
                "product_ids": product_ids,
                "user_id": self.user_id
            },
            name="/api/orders [create]",
            catch_response=True
        ) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Got {response.status_code}")
    
    @task(5)  # 5% of traffic - Check user's orders (KILLER N+1 problem!)
    def view_orders(self):
        """View user's order history - triggers massive N+1 query cascade!"""
        with self.client.get(
            f"/api/orders/user/{self.user_id}",
            name="/api/orders/user/[id] [N+1 HEAVY]",
            catch_response=True
        ) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Got {response.status_code}")
    
    @task(10)  # 10% of traffic - Get personalized recommendations (MOST EXPENSIVE!)
    def get_recommendations(self):
        """Get recommendations - triggers ML model + multiple queries + external calls"""
        with self.client.get(
            f"/api/products/recommendations/{self.user_id}",
            name="/api/products/recommendations [ML + MATRIX OPS]",
            catch_response=True
        ) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Got {response.status_code}")
    
    @task(5)  # 5% of traffic - User profile
    def view_profile(self):
        """View user profile"""
        with self.client.get(
            f"/api/users/{self.user_id}",
            name="/api/users/[id]",
            catch_response=True
        ) as response:
            if response.status_code == 200:
                response.success()
            elif response.status_code == 404:
                response.success()
            else:
                response.failure(f"Got {response.status_code}")
    
    @task(15)  # 15% of traffic - Trending products (HOT during sales!)
    def view_trending(self):
        """View trending products - very popular during Big Billion Day"""
        with self.client.get(
            "/api/products/trending?limit=20",
            name="/api/products/trending [HOT]",
            catch_response=True
        ) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Got {response.status_code}")
    
    @task(12)  # 12% of traffic - Flash deals (VERY HOT!)
    def view_deals(self):
        """View flash deals - massive traffic during sales"""
        with self.client.get(
            "/api/products/deals?limit=15",
            name="/api/products/deals [FLASH SALE]",
            catch_response=True
        ) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Got {response.status_code}")
    
    @task(10)  # 10% of traffic - Cart operations
    def manage_cart(self):
        """Add items to cart - constant during Big Billion Day"""
        product_id = random.randint(1, 1000)
        
        with self.client.post(
            f"/api/cart/add?user_id={self.user_id}",
            json={"product_id": product_id, "quantity": random.randint(1, 3)},
            name="/api/cart/add [FREQUENT]",
            catch_response=True
        ) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Got {response.status_code}")
    
    @task(8)  # 8% of traffic - View cart
    def view_cart(self):
        """View cart - users constantly checking their cart"""
        with self.client.get(
            f"/api/cart/{self.user_id}",
            name="/api/cart/[user_id] [N+1]",
            catch_response=True
        ) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Got {response.status_code}")
    
    @task(3)  # 3% of traffic - Checkout (expensive but crucial!)
    def checkout(self):
        """Checkout cart - most expensive operation!"""
        with self.client.post(
            f"/api/cart/checkout/{self.user_id}",
            name="/api/cart/checkout [TRANSACTION]",
            catch_response=True
        ) as response:
            if response.status_code == 200:
                response.success()
            else:
                response.failure(f"Got {response.status_code}")


@events.test_start.add_listener
def on_test_start(environment, **kwargs):
    """Called when test starts"""
    print("\n" + "="*60)
    print("🛒 FLIPKART-STYLE E-COMMERCE LOAD TEST")
    print("="*60)
    print(f"Target: {environment.host}")
    print(f"Users: {environment.runner.target_user_count if hasattr(environment.runner, 'target_user_count') else 'N/A'}")
    print("\nTraffic Distribution:")
    print("  📦 Product browsing: 60%")
    print("  🔍 Search: 20%")
    print("  🛒 Orders: 15%")
    print("  👤 User profiles: 5%")
    print("="*60 + "\n")


@events.test_stop.add_listener  
def on_test_stop(environment, **kwargs):
    """Called when test stops"""
    print("\n" + "="*60)
    print("✅ LOAD TEST COMPLETED")
    print("="*60 + "\n")

