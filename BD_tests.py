from django.test import TestCase
from apps.products.models import Product, Order 

class DatabaseTests(TestCase):

    def setUp(self):
        self.product = Product.objects.create(name="Test Product", price=100.0, stock=50)

    # Тест создания записи в БД
    def test_create_product(self):
        product = Product.objects.create(name="New Product", price=150.0, stock=20)
        self.assertEqual(product.name, "New Product")
        self.assertEqual(Product.objects.count(), 2) 

    # Тест отношения между моделями (например, заказ и продукт)
    def test_order_product_relation(self):
        order = Order.objects.create(product=self.product, quantity=5, total_price=500.0)
        self.assertEqual(order.product.name, "Test Product")
        self.assertEqual(order.product.stock, 50)  
        self.assertEqual(Order.objects.filter(product=self.product).count(), 1)

    # Тест валидации модели (ошибка при некорректных данных)
    def test_product_validation_fail(self):
        with self.assertRaises(ValueError):  
            Product.objects.create(name="", price=-10.0, stock=20)
        self.assertEqual(Product.objects.count(), 1)  

    # Тест сложного ORM-запроса (фильтрация и агрегация)
    def test_product_query_aggregation(self):
        Product.objects.create(name="Cheap Product", price=50.0, stock=10)
        expensive_products = Product.objects.filter(price__gt=75.0)
        self.assertEqual(expensive_products.count(), 2)
        avg_price = Product.objects.aggregate(avg=Avg('price'))['avg']
        self.assertEqual(avg_price, 100.0)  

    # Тест транзакции БД (атомарность операций)
    from django.db import transaction
    def test_atomic_transaction(self):
        with transaction.atomic():
            product = Product.objects.create(name="Transactional Product", price=200.0, stock=30)
            raise ValueError("Simulate error")  
        self.assertFalse(Product.objects.filter(name="Transactional Product").exists())
