import pytest
from rest_framework.test import APIClient
from rest_framework import status
from django.core.management import call_command
from apps.users.models import User 
from apps.products.models import Product  

# Фикстура для авторизованного клиента
@pytest.fixture
def api_client(db):
    call_command("create_roles")  
    user = User.objects.create_user(
        username="testuser", email="testuser@example.com", password="TestPass123!",
        is_active=True, is_staff=True, is_superuser=True,
    )
    client = APIClient()
    client.login(email="testuser@example.com", password="TestPass123!")
    return client

# Фикстура для тестовых данных
@pytest.fixture
def product(db):
    return Product.objects.create(name="Test Product", price=100.0, stock=50)

# Успешный тест создания продукта через API
def test_post_product_success(api_client, db):
    url = "/api/v1/products/"
    data = {"name": "New Product", "price": 150.0, "stock": 20}
    response = api_client.post(url, data, format="json")
    print(response.json())
    assert response.status_code == status.HTTP_201_CREATED
    assert response.data["name"] == "New Product"
    assert Product.objects.filter(name="New Product").exists()

# Тест ошибки при создании продукта с невалидными данными
def test_post_product_fail_invalid_data(api_client, db):
    url = "/api/v1/products/"
    data = {"name": "", "price": -10.0, "stock": 20}
    response = api_client.post(url, data, format="json")
    print(response.json())
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert "name" in response.data
    assert "price" in response.data
    assert not Product.objects.filter(price=-10.0).exists()

# Тест получения списка продуктов
def test_get_products_list(api_client, product):
    url = "/api/v1/products/"
    response = api_client.get(url)
    print(response.json())
    assert response.status_code == status.HTTP_200_OK
    assert len(response.data) == 1
    assert response.data[0]["name"] == "Test Product"

# Тест обновления продукта (PATCH)
def test_patch_product_success(api_client, product):
    url = f"/api/v1/products/{product.id}/"
    data = {"stock": 30}
    response = api_client.patch(url, data, format="json")
    print(response.json())
    assert response.status_code == status.HTTP_200_OK
    assert response.data["stock"] == 30
    product.refresh_from_db()
    assert product.stock == 30

# Тест ошибки при обновлении с несуществующим ID
def test_patch_product_fail_wrong_id(api_client):
    url = f"/api/v1/products/{uuid.uuid4()}/"
    data = {"stock": 30}
    response = api_client.patch(url, data, format="json")
    print(response.json())
    assert response.status_code == status.HTTP_404_NOT_FOUND
