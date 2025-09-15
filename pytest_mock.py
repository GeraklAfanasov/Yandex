import pytest
from unittest.mock import patch
from apps.products.utils import calculate_discount, validate_email

# Unit-тест для функции расчёта скидки
def test_calculate_discount_success():
    price = 100.0
    discount_percent = 20
    result = calculate_discount(price, discount_percent)
    assert result == 80.0

# Тест ошибки в функции расчёта скидки
def test_calculate_discount_fail_negative_percent():
    price = 100.0
    discount_percent = -10
    with pytest.raises(ValueError, match="Discount percent cannot be negative"):
        calculate_discount(price, discount_percent)

# Unit-тест с параметризацией 
@pytest.mark.parametrize("email, expected", [
    ("valid@example.com", True),
    ("invalid@.com", False),
    ("no_at_symbol.com", False),
])
def test_validate_email(email, expected):
    result = validate_email(email)
    assert result == expected

# Unit-тест с моками
@patch('requests.get')
def test_external_api_call_mock(mock_get):
    mock_get.return_value.json.return_value = {"status": "success"}
    result = fetch_external_data("https://api.example.com/data")
    assert result["status"] == "success"
    mock_get.assert_called_once_with("https://api.example.com/data")

# Тест для метода модели 
def test_product_model_method(db):
    product = Product(name="Test", price=100.0, stock=50)
    product.save()
    assert product.get_discounted_price(10) == 90.0 
