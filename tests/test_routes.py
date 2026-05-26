# tests/test_routes.py
# Unit tests for Flask API endpoints

import pytest
from app import create_app
from app.data import inventory


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_get_all_items(client):
    response = client.get("/inventory")
    assert response.status_code == 200
    assert isinstance(response.get_json(), list)


def test_get_single_item(client):
    response = client.get("/inventory/1")
    assert response.status_code == 200
    assert response.get_json()["id"] == 1


def test_get_single_item_not_found(client):
    response = client.get("/inventory/999")
    assert response.status_code == 404
    assert response.get_json()["error"] == "Item not found"


def test_add_item(client):
    payload = {
        "product_name": "Test Product",
        "brands": "Test Brand",
        "barcode": "1234567890",
        "category": "Test",
        "quantity": 10,
        "price": 1.99,
        "ingredients_text": "Test ingredients"
    }
    response = client.post("/inventory", json=payload)
    assert response.status_code == 201
    data = response.get_json()
    assert data["product_name"] == "Test Product"
    assert "id" in data


def test_add_item_missing_name(client):
    response = client.post("/inventory", json={"brands": "X"})
    assert response.status_code == 400
    assert response.get_json()["error"] == "product_name is required"


def test_update_item(client):
    response = client.patch("/inventory/1", json={"quantity": 999, "price": 9.99})
    assert response.status_code == 200
    data = response.get_json()
    assert data["quantity"] == 999
    assert data["price"] == 9.99


def test_update_item_not_found(client):
    response = client.patch("/inventory/999", json={"quantity": 1})
    assert response.status_code == 404


def test_delete_item(client):
    # Add an item first then delete it
    payload = {"product_name": "To Delete", "quantity": 1, "price": 0.5}
    add_response = client.post("/inventory", json=payload)
    item_id = add_response.get_json()["id"]

    delete_response = client.delete(f"/inventory/{item_id}")
    assert delete_response.status_code == 200
    assert "deleted successfully" in delete_response.get_json()["message"]


def test_delete_item_not_found(client):
    response = client.delete("/inventory/999")
    assert response.status_code == 404