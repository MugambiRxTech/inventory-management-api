# Inventory Management System

A Flask REST API with CLI interface for managing retail inventory, integrated with OpenFoodFacts API for real-time product data.

## Setup

```bash
git clone <your-repo-url>
cd inventory-management-api
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python run.py
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/inventory` | Fetch all items |
| GET | `/inventory/<id>` | Fetch single item |
| POST | `/inventory` | Add new item |
| PATCH | `/inventory/<id>` | Update item |
| DELETE | `/inventory/<id>` | Delete item |
| GET | `/inventory/search/<barcode>` | Search OpenFoodFacts |

## CLI Usage

```bash
python cli.py
```

Options: View all, View one, Add, Update, Delete, Search by barcode.

## Tests

```bash
pytest tests/ -v
```

## External API

Uses [OpenFoodFacts API](https://openfoodfacts.github.io/openfoodfacts-server/api/) to fetch product data by barcode.