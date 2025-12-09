import unittest
from models.product import Product
from models.service import Service
from models.material import Material
from models.order import Order
from models.discount import PercentageDiscount, NoDiscount
from models.enums import OrderStatus

class TestProduct(unittest.TestCase):
    
    def setUp(self):
        self.product = Product(name="Товар", price=100.0, quantity=2, weight_kg=0.5)
    
    def test_product_creation(self):
        self.assertEqual(self.product.name, "Товар")
        self.assertEqual(self.product.price, 100.0)
        self.assertEqual(self.product.quantity, 2)
        self.assertEqual(self.product.weight_kg, 0.5)
    
    def test_product_calculate_total(self):
        self.assertEqual(self.product.calculate_total(), 200.0)
    
    def test_product_get_weight(self):
        self.assertEqual(self.product.get_weight(), 1.0)
    
    def test_product_invalid_price(self):
        with self.assertRaises(ValueError):
            Product(name="Товар", price=-10.0)
    
    def test_product_invalid_quantity(self):
        with self.assertRaises(ValueError):
            Product(name="Товар", price=100.0, quantity=0)

class TestService(unittest.TestCase):
    
    def setUp(self):
        self.service = Service(name="Услуга", price_per_unit=50.0, quantity=3, unit_type="час")
    
    def test_service_creation(self):
        self.assertEqual(self.service.name, "Услуга")
        self.assertEqual(self.service.price_per_unit, 50.0)
        self.assertEqual(self.service.quantity, 3)
        self.assertEqual(self.service.unit_type, "час")
    
    def test_service_calculate_total(self):
        self.assertEqual(self.service.calculate_total(), 150.0)
    
    def test_service_get_weight(self):
        self.assertEqual(self.service.get_weight(), 0.0)

class TestMaterial(unittest.TestCase):
    
    def setUp(self):
        self.material = Material(name="Материал", quantity=5, unit_price=20.0)
    
    def test_material_creation(self):
        self.assertEqual(self.material.name, "Материал")
        self.assertEqual(self.material.quantity, 5)
        self.assertEqual(self.material.unit_price, 20.0)
    
    def test_material_calculate_total(self):
        self.assertEqual(self.material.calculate_total(), 100.0)

class TestOrder(unittest.TestCase):
    
    def setUp(self):
        self.order = Order(customer_name="Иван", discount=NoDiscount())
    
    def test_order_creation(self):
        self.assertEqual(self.order.customer_name, "Иван")
        self.assertEqual(self.order.status, OrderStatus.NEW)
        self.assertEqual(len(self.order.items), 0)
    
    def test_order_add_item(self):
        product = Product(name="Товар", price=100.0, quantity=1)
        self.order.add_item(product)
        self.assertEqual(len(self.order.items), 1)
        self.assertEqual(self.order.items[0].name, "Товар")
    
    def test_order_calculate_total_no_discount(self):
        product = Product(name="Товар", price=100.0, quantity=2)
        self.order.add_item(product)
        self.assertEqual(self.order.calculate_total(), 200.0)
    
    def test_order_calculate_total_with_discount(self):
        product = Product(name="Товар", price=100.0, quantity=2)
        self.order.add_item(product)
        self.order.discount = PercentageDiscount(10)
        self.assertEqual(self.order.calculate_total(), 180.0)
    
    def test_order_remove_item(self):
        product = Product(name="Товар", price=100.0, quantity=1)
        self.order.add_item(product)
        self.order.remove_item(0)
        self.assertEqual(len(self.order.items), 0)
    
    def test_order_get_total_weight(self):
        product = Product(name="Товар", price=100.0, quantity=2, weight_kg=0.5)
        self.order.add_item(product)
        self.assertEqual(self.order.get_total_weight(), 1.0)

if __name__ == '__main__':
    unittest.main()
