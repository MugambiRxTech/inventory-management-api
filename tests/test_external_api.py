# tests/test_external_api.py
# Unit tests for OpenFoodFacts external API integration

import pytest
from unittest.mock import patch, Mock
from app import create_app


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_search_by_barcode_success(client):
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "status": 1,
        "product": {
            "product_name": "Nutella",
            "brands": "Ferrero",
            "ingredients_text": "Sugar, palm oil, hazelnuts"
        }
    }

    with patch("app.routes.requests.get", return_value=mock_response):
        response = client.get("/inventory/search/737628064502")
        assert response.status_code == 200
        data = response.get_json()
        assert data["product_name"] == "Nutella"
        assert data["brands"] == "Ferrero"
        assert data["barcode"] == "737628064502"


def test_search_by_barcode_not_found(client):
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"status": 0}

    with patch("app.routes.requests.get", return_value=mock_response):
        response = client.get("/inventory/search/0000000000000")
        assert response.status_code == 404
        assert response.get_json()["error"] == "Product not found on OpenFoodFacts"


def test_search_by_barcode_api_failure(client):
    import requests as req
    with patch("app.routes.requests.get", side_effect=req.exceptions.RequestException("timeout")):
        response = client.get("/inventory/search/737628064502")
        assert response.status_code == 503
        assert "External API failure" in response.get_json()["error"]