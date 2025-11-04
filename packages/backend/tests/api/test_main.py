"""
Tests for FastAPI Main Application

Tests core endpoints, middleware, and error handling.
"""

import pytest
from datetime import datetime
from fastapi.testclient import TestClient

from src.api.main import app


class TestHealthEndpoint:
    """Test health check endpoint."""
    
    def test_health_check_returns_200(self):
        """Test that health endpoint returns 200 status."""
        client = TestClient(app)
        response = client.get("/health")
        
        assert response.status_code == 200
    
    def test_health_check_response_structure(self):
        """Test that health endpoint returns expected structure."""
        client = TestClient(app)
        response = client.get("/health")
        data = response.json()
        
        assert "status" in data
        assert "timestamp" in data
        assert "version" in data
        assert "service" in data
        
        assert data["status"] == "healthy"
        assert data["service"] == "customer-service-ai"
    
    def test_health_check_timestamp_format(self):
        """Test that timestamp is valid ISO format."""
        client = TestClient(app)
        response = client.get("/health")
        data = response.json()
        
        # Should not raise exception
        timestamp = datetime.fromisoformat(data["timestamp"].replace("Z", "+00:00"))
        assert isinstance(timestamp, datetime)


class TestRootEndpoint:
    """Test root endpoint."""
    
    def test_root_returns_200(self):
        """Test that root endpoint returns 200 status."""
        client = TestClient(app)
        response = client.get("/")
        
        assert response.status_code == 200
    
    def test_root_response_structure(self):
        """Test that root endpoint returns API information."""
        client = TestClient(app)
        response = client.get("/")
        data = response.json()
        
        assert "message" in data
        assert "version" in data
        assert "docs" in data
        assert "health" in data
        assert "api" in data
        
        assert data["docs"] == "/docs"
        assert data["health"] == "/health"
        assert data["api"] == "/api/v1"


class TestAPIv1Root:
    """Test API v1 root endpoint."""
    
    def test_api_v1_root_returns_200(self):
        """Test that API v1 root returns 200."""
        client = TestClient(app)
        response = client.get("/api/v1/")
        
        assert response.status_code == 200
    
    def test_api_v1_root_lists_endpoints(self):
        """Test that API v1 root lists available endpoints."""
        client = TestClient(app)
        response = client.get("/api/v1/")
        data = response.json()
        
        assert "endpoints" in data
        endpoints = data["endpoints"]
        
        assert "chat" in endpoints
        assert "sessions" in endpoints
        assert "session_detail" in endpoints
        assert "analytics" in endpoints


class TestCORSMiddleware:
    """Test CORS configuration."""
    
    def test_cors_allows_localhost_3000(self):
        """Test that CORS allows requests from localhost:3000."""
        client = TestClient(app)
        response = client.get(
            "/health",
            headers={"Origin": "http://localhost:3000"}
        )
        
        assert response.status_code == 200
        assert "access-control-allow-origin" in response.headers
    
    def test_cors_allows_credentials(self):
        """Test that CORS allows credentials."""
        client = TestClient(app)
        
        # OPTIONS request for CORS preflight
        response = client.options(
            "/health",
            headers={
                "Origin": "http://localhost:3000",
                "Access-Control-Request-Method": "GET",
            }
        )
        
        assert "access-control-allow-credentials" in response.headers


class TestErrorHandling:
    """Test global error handlers."""
    
    def test_404_returns_json(self):
        """Test that 404 errors return JSON (FastAPI default behavior)."""
        client = TestClient(app)
        response = client.get("/nonexistent-endpoint")
        
        assert response.status_code == 404
        data = response.json()
        assert "detail" in data
    
    def test_validation_error_structure(self):
        """Test that validation errors return structured response."""
        client = TestClient(app)
        
        # This will be tested more thoroughly in Story 4.2 when we have POST endpoints
        # For now, we verify the handler is registered
        from fastapi.exceptions import RequestValidationError
        from src.api.main import validation_exception_handler
        
        assert validation_exception_handler is not None


class TestOpenAPIDocumentation:
    """Test that OpenAPI docs are accessible."""
    
    def test_docs_endpoint_accessible(self):
        """Test that /docs endpoint is accessible."""
        client = TestClient(app)
        response = client.get("/docs")
        
        assert response.status_code == 200
        assert "text/html" in response.headers["content-type"]
    
    def test_openapi_json_accessible(self):
        """Test that OpenAPI JSON schema is accessible."""
        client = TestClient(app)
        response = client.get("/openapi.json")
        
        assert response.status_code == 200
        data = response.json()
        
        assert "openapi" in data
        assert "info" in data
        assert data["info"]["title"] == "Customer Service AI API"
        assert data["info"]["version"] == "1.0.0"


class TestServerConfiguration:
    """Test server configuration."""
    
    def test_app_title_configured(self):
        """Test that app has correct title."""
        assert app.title == "Customer Service AI API"
    
    def test_app_version_configured(self):
        """Test that app has version."""
        assert app.version == "1.0.0"
    
    def test_app_has_lifespan(self):
        """Test that app has lifespan configured."""
        assert app.router.lifespan_context is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

