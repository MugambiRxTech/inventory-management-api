# tests/test_cli.py
# Unit tests for CLI commands

import pytest
from unittest.mock import patch, Mock
import cli


def test_get_all_items(capsys):
    mock_response = Mock()
    mock_response.json.return_value = [
        {
            "id": 1,
            "product_name": "Organic Almond Milk",
            "brands": "Silk",
            "quantity": 50,
            "price": 3.99
        }
    ]

    with patch("cli.requests.get", return_value=mock_response):
        cli.get_all_items()
        captured = capsys.readouterr()
        assert "Organic Almond Milk" in captured.out
        assert "Silk" in captured.out


def test_get_single_item_found(capsys):
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "id": 1,
        "product_name": "Organic Almond Milk",
        "brands": "Silk",
        "quantity": 50,
        "price": 3.99
    }

    with patch("cli.requests.get", return_value=mock_response):
        with patch("builtins.input", return_value="1"):
            cli.get_single_item()
            captured = capsys.readouterr()
            assert "Organic Almond Milk" in captured.out


def test_get_single_item_not_found(capsys):
    mock_response = Mock()
    mock_response.status_code = 404
    mock_response.json.return_value = {"error": "Item not found"}

    with patch("cli.requests.get", return_value=mock_response):
        with patch("builtins.input", return_value="999"):
            cli.get_single_item()
            captured = capsys.readouterr()
            assert "Item not found" in captured.out


def test_add_item(capsys):
    mock_response = Mock()
    mock_response.status_code = 201
    mock_response.json.return_value = {
        "id": 6,
        "product_name": "Test Product",
        "brands": "Test Brand",
        "quantity": 10,
        "price": 1.99
    }

    inputs = ["Test Product", "Test Brand", "1234567890", "Snacks", "10", "1.99", ""]
    with patch("cli.requests.post", return_value=mock_response):
        with patch("builtins.input", side_effect=inputs):
            cli.add_item()
            captured = capsys.readouterr()
            assert "Test Product" in captured.out


def test_delete_item(capsys):
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"message": "Item 1 deleted successfully"}

    with patch("cli.requests.delete", return_value=mock_response):
        with patch("builtins.input", side_effect=["1", "y"]):
            cli.delete_item()
            captured = capsys.readouterr()
            assert "deleted successfully" in captured.out


def test_invalid_menu_choice(capsys):
    with patch("builtins.input", side_effect=["9", "7"]):
        cli.main()
        captured = capsys.readouterr()
        assert "Invalid choice" in captured.out