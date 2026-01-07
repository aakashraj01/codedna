"""
API endpoint tests
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


class TestHealthEndpoints:
    """Test health check endpoints"""
    
    def test_health_check(self):
        """Test basic health check"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "codedna-api"
    
    def test_root_endpoint(self):
        """Test root endpoint"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "CodeDNA" in data["message"]


class TestProjectsAPI:
    """Test projects API endpoints"""
    
    def test_list_projects_empty(self):
        """Test listing projects when none exist"""
        response = client.get("/api/v1/projects")
        assert response.status_code == 200
        data = response.json()
        assert "projects" in data
        assert "total" in data
    
    def test_create_project(self):
        """Test project creation"""
        project_data = {
            "name": "Test Project",
            "description": "Test Description",
            "target_service_name": "test-api",
            "target_service_url": "http://localhost:8001"
        }
        
        response = client.post("/api/v1/projects", json=project_data)
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == project_data["name"]
        assert "id" in data
    
    def test_get_project_not_found(self):
        """Test getting non-existent project"""
        fake_uuid = "00000000-0000-0000-0000-000000000000"
        response = client.get(f"/api/v1/projects/{fake_uuid}")
        assert response.status_code == 404


class TestOptimizationAPI:
    """Test optimization API endpoints"""
    
    def test_start_optimization_invalid_project(self):
        """Test starting optimization with invalid project"""
        fake_uuid = "00000000-0000-0000-0000-000000000000"
        
        optimization_data = {
            "project_id": fake_uuid,
            "population_size": 10,
            "max_generations": 20
        }
        
        response = client.post("/api/v1/optimization/start", json=optimization_data)
        assert response.status_code == 404
    
    def test_get_optimization_not_found(self):
        """Test getting non-existent optimization"""
        fake_uuid = "00000000-0000-0000-0000-000000000000"
        response = client.get(f"/api/v1/optimization/{fake_uuid}")
        assert response.status_code == 404

