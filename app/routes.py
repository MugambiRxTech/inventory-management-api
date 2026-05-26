# app/routes.py
# Flask REST API endpoints for inventory management

from flask import Blueprint, jsonify, request
import requests
from app.data import inventory

inventory_bp = Blueprint('inventory', __name__)

# Helper to find item by ID
def find_item(item_id):
    return next((item for item in inventory if item["id"] == item_id), None)


# GET /inventory - Fetch all items
@inventory_bp.route('/inventory', methods=['GET'])
def get_all_items():
    return jsonify(inventory), 200


# GET /inventory/<id> - Fetch a single item
@inventory_bp.route('/inventory/<int:item_id>', methods=['GET'])
def get_item(item_id):
    item = find_item(item_id)
    if item:
        return jsonify(item), 200
    return jsonify({"error": "Item not found"}), 404


# POST /inventory - Add a new item
@inventory_bp.route('/inventory', methods=['POST'])
def add_item():
    data = request.get_json()
    if not data or not data.get("product_name"):
        return jsonify({"error": "product_name is required"}), 400

    new_id = max(item["id"] for item in inventory) + 1 if inventory else 1
    new_item = {
        "id": new_id,
        "product_name": data.get("product_name"),
        "brands": data.get("brands", "Unknown"),
        "barcode": data.get("barcode", ""),
        "category": data.get("category", "General"),
        "quantity": data.get("quantity", 0),
        "price": data.get("price", 0.0),
        "ingredients_text": data.get("ingredients_text", "")
    }
    inventory.append(new_item)
    return jsonify(new_item), 201


# PATCH /inventory/<id> - Update an item
@inventory_bp.route('/inventory/<int:item_id>', methods=['PATCH'])
def update_item(item_id):
    item = find_item(item_id)
    if not item:
        return jsonify({"error": "Item not found"}), 404

    data = request.get_json()
    for key in ["product_name", "brands", "barcode", "category", "quantity", "price", "ingredients_text"]:
        if key in data:
            item[key] = data[key]

    return jsonify(item), 200


# DELETE /inventory/<id> - Remove an item
@inventory_bp.route('/inventory/<int:item_id>', methods=['DELETE'])
def delete_item(item_id):
    item = find_item(item_id)
    if not item:
        return jsonify({"error": "Item not found"}), 404

    inventory.remove(item)
    return jsonify({"message": f"Item {item_id} deleted successfully"}), 200


# GET /inventory/search/<barcode> - Fetch from OpenFoodFacts by barcode
@inventory_bp.route('/inventory/search/<barcode>', methods=['GET'])
def search_by_barcode(barcode):
    url = f"https://world.openfoodfacts.org/api/v0/product/{barcode}.json"
    try:
        response = requests.get(url, timeout=10, headers={"User-Agent": "InventoryApp/1.0"})
        response.raise_for_status()
        data = response.json()
        if data.get("status") == 1:
            product = data["product"]
            return jsonify({
                "product_name": product.get("product_name", "N/A"),
                "brands": product.get("brands", "N/A"),
                "ingredients_text": product.get("ingredients_text", "N/A"),
                "barcode": barcode
            }), 200
        return jsonify({"error": "Product not found on OpenFoodFacts"}), 404
    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"External API failure: {str(e)}"}), 503