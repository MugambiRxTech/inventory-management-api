# cli.py
# CLI interface to interact with the Inventory Management API

import requests
import json

BASE_URL = "http://127.0.0.1:5000"


def display_menu():
    print("\n===== Inventory Management System =====")
    print("1. View all inventory items")
    print("2. View a single item")
    print("3. Add a new item")
    print("4. Update an item")
    print("5. Delete an item")
    print("6. Search product on OpenFoodFacts (by barcode)")
    print("7. Exit")
    print("========================================")


def get_all_items():
    response = requests.get(f"{BASE_URL}/inventory")
    items = response.json()
    if not items:
        print("No items in inventory.")
        return
    print("\n--- Inventory ---")
    for item in items:
        print(f"[{item['id']}] {item['product_name']} | {item['brands']} | Qty: {item['quantity']} | Price: ${item['price']}")


def get_single_item():
    try:
        item_id = int(input("Enter item ID: "))
        response = requests.get(f"{BASE_URL}/inventory/{item_id}")
        if response.status_code == 200:
            item = response.json()
            print(f"\n--- Item {item_id} ---")
            for key, value in item.items():
                print(f"  {key}: {value}")
        else:
            print(f"Error: {response.json().get('error')}")
    except ValueError:
        print("Invalid ID. Please enter a number.")


def add_item():
    print("\n--- Add New Item ---")
    product_name = input("Product name: ").strip()
    if not product_name:
        print("Product name is required.")
        return
    brands = input("Brand: ").strip() or "Unknown"
    barcode = input("Barcode: ").strip()
    category = input("Category: ").strip() or "General"
    try:
        quantity = int(input("Quantity: "))
        price = float(input("Price: "))
    except ValueError:
        print("Invalid quantity or price.")
        return
    ingredients = input("Ingredients (optional): ").strip()

    payload = {
        "product_name": product_name,
        "brands": brands,
        "barcode": barcode,
        "category": category,
        "quantity": quantity,
        "price": price,
        "ingredients_text": ingredients
    }
    response = requests.post(f"{BASE_URL}/inventory", json=payload)
    if response.status_code == 201:
        print(f"Item added: {response.json()}")
    else:
        print(f"Error: {response.json().get('error')}")


def update_item():
    try:
        item_id = int(input("Enter item ID to update: "))
    except ValueError:
        print("Invalid ID.")
        return

    print("Leave blank to skip a field.")
    payload = {}
    quantity = input("New quantity: ").strip()
    price = input("New price: ").strip()
    product_name = input("New product name: ").strip()

    if quantity:
        try:
            payload["quantity"] = int(quantity)
        except ValueError:
            print("Invalid quantity.")
            return
    if price:
        try:
            payload["price"] = float(price)
        except ValueError:
            print("Invalid price.")
            return
    if product_name:
        payload["product_name"] = product_name

    if not payload:
        print("Nothing to update.")
        return

    response = requests.patch(f"{BASE_URL}/inventory/{item_id}", json=payload)
    if response.status_code == 200:
        print(f"Updated: {response.json()}")
    else:
        print(f"Error: {response.json().get('error')}")


def delete_item():
    try:
        item_id = int(input("Enter item ID to delete: "))
    except ValueError:
        print("Invalid ID.")
        return
    confirm = input(f"Are you sure you want to delete item {item_id}? (y/n): ").strip().lower()
    if confirm != 'y':
        print("Cancelled.")
        return
    response = requests.delete(f"{BASE_URL}/inventory/{item_id}")
    if response.status_code == 200:
        print(response.json().get("message"))
    else:
        print(f"Error: {response.json().get('error')}")


def search_openfoodfacts():
    barcode = input("Enter barcode to search on OpenFoodFacts: ").strip()
    if not barcode:
        print("Barcode is required.")
        return
    response = requests.get(f"{BASE_URL}/inventory/search/{barcode}")
    if response.status_code == 200:
        product = response.json()
        print("\n--- Product Found ---")
        for key, value in product.items():
            print(f"  {key}: {value}")
        add = input("\nAdd this product to inventory? (y/n): ").strip().lower()
        if add == 'y':
            try:
                quantity = int(input("Quantity: "))
                price = float(input("Price: "))
            except ValueError:
                print("Invalid quantity or price.")
                return
            payload = {**product, "quantity": quantity, "price": price}
            add_response = requests.post(f"{BASE_URL}/inventory", json=payload)
            if add_response.status_code == 201:
                print(f"Added to inventory: {add_response.json()}")
            else:
                print(f"Error: {add_response.json().get('error')}")
    else:
        print(f"Error: {response.json().get('error')}")


def main():
    while True:
        display_menu()
        choice = input("Enter choice (1-7): ").strip()
        if choice == '1':
            get_all_items()
        elif choice == '2':
            get_single_item()
        elif choice == '3':
            add_item()
        elif choice == '4':
            update_item()
        elif choice == '5':
            delete_item()
        elif choice == '6':
            search_openfoodfacts()
        elif choice == '7':
            print("Goodbye!")
            break
        else:
            print("Invalid choice. Enter 1-7.")


if __name__ == '__main__':
    main()