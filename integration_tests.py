import pytest
from unittest.mock import patch
from rest_framework.test import APIClient
from rest_framework import status
from apps.products.models import Product

# Фикстура для клиента
@pytest.fixture
def api_client(db):
    client = APIClient()
    return client

# Интеграционный тест API + БД
def test_api_create_product_integrated(api_client, db):
    url = "/api/v1/products/"
    data = {"name": "Integrated Product", "price": 200.0, "stock": 30}
    response = api_client.post(url, data, format="json")
    print(response.json())
    assert response.status_code == status.HTTP_201_CREATED
    assert Product.objects.filter(name="Integrated Product").exists()

# Тест с моками внешнего сервиса (например, оплата)
@patch('apps.products.utils.process_payment')
def test_api_order_with_mock(mock_process_payment, api_client, db):
    product = Product.objects.create(name="Order Product", price=100.0, stock=10)
    mock_process_payment.return_value = {"status": "paid"}
    url = "/api/v1/orders/"
    data = {"product_id": product.id, "quantity": 5}
    response = api_client.post(url, data, format="json")
    print(response.json())
    assert response.status_code == status.HTTP_201_CREATED
    mock_process_payment.assert_called_once_with(product.price * 5)
    order = Order.objects.filter(product=product).first()
    assert order.total_price == 500.0

# Тест ошибки в интеграции (некорректные данные в БД после API)
def test_api_update_product_integrated_fail(api_client, db):
    product = Product.objects.create(name="Update Product", price=100.0, stock=10)
    url = f"/api/v1/products/{product.id}/"
    data = {"stock": -5}
    response = api_client.patch(url, data, format="json")
    print(response.json())
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    product.refresh_from_db()
    assert product.stock == 10  
# Параметризованный интеграционный тест для нескольких сценариев
@pytest.mark.parametrize("quantity, expected_status", [
    (5, status.HTTP_201_CREATED),
    (100, status.HTTP_400_BAD_REQUEST),  
])
def test_api_order_parametrized(api_client, db, quantity, expected_status):
    product = Product.objects.create(name="Param Product", price=100.0, stock=10)
    url = "/api/v1/orders/"
    data = {"product_id": product.id, "quantity": quantity}
    response = api_client.post(url, data, format="json")
    print(response.json())
    assert response.status_code == expected_status
    if expected_status == status.HTTP_201_CREATED:
        assert Order.objects.filter(product=product, quantity=quantity).exists()
