import unittest
import tempfile
from pathlib import Path
from models.product import Product
from models.service import Service
from models.order import Order
from models.discount import NoDiscount
from services.logger_service import LoggerService
from services.persistence_service import PersistenceService
from services.catalog_service import CatalogService
from services.order_service import OrderService
from services.csv_export_service import CSVExportService

class TestCatalogService(unittest.TestCase):
    
    def setUp(self):
        self.logger = LoggerService()
        with tempfile.TemporaryDirectory() as tmpdir:
            self.persistence = PersistenceService(str(Path(tmpdir) / "test.json"))
            self.catalog = CatalogService(self.logger, self.persistence)
    
    def test_add_product(self):
        product = Product(name="Тест", price=100.0)
        self.catalog.add_product(product)
        products = self.catalog.get_products()
        self.assertEqual(len(products), 1)
        self.assertEqual(products[0].name, "Тест")
    
    def test_add_service(self):
        service = Service(name="Услуга", price_per_unit=50.0)
        self.catalog.add_service(service)
        services = self.catalog.get_services()
        self.assertEqual(len(services), 1)
        self.assertEqual(services[0].name, "Услуга")
    
    def test_get_product_by_name(self):
        product = Product(name="Товар", price=100.0)
        self.catalog.add_product(product)
        found = self.catalog.get_product_by_name("Товар")
        self.assertIsNotNone(found)
        self.assertEqual(found.name, "Товар")
    
    def test_get_service_by_name(self):
        service = Service(name="Услуга", price_per_unit=50.0)
        self.catalog.add_service(service)
        found = self.catalog.get_service_by_name("Услуга")
        self.assertIsNotNone(found)
        self.assertEqual(found.name, "Услуга")
    
    def test_remove_product(self):
        product = Product(name="Товар", price=100.0)
        self.catalog.add_product(product)
        self.catalog.remove_product(0)
        products = self.catalog.get_products()
        self.assertEqual(len(products), 0)
    
    def test_catalog_stats(self):
        product = Product(name="Товар", price=100.0)
        service = Service(name="Услуга", price_per_unit=50.0)
        self.catalog.add_product(product)
        self.catalog.add_service(service)
        stats = self.catalog.get_catalog_stats()
        self.assertEqual(stats['products_count'], 1)
        self.assertEqual(stats['services_count'], 1)
        self.assertEqual(stats['total_items'], 2)

class TestOrderService(unittest.TestCase):
    
    def setUp(self):
        self.logger = LoggerService()
        with tempfile.TemporaryDirectory() as tmpdir:
            self.persistence = PersistenceService(str(Path(tmpdir) / "test.json"))
            self.csv_exporter = CSVExportService(tmpdir)
            self.order_service = OrderService(self.persistence, self.logger, self.csv_exporter)
    
    def test_add_order(self):
        order = Order(customer_name="Клиент")
        self.order_service.add_order(order)
        orders = self.order_service.get_orders()
        self.assertEqual(len(orders), 1)
        self.assertEqual(orders[0].customer_name, "Клиент")
    
    def test_find_order_by_customer(self):
        order = Order(customer_name="Иван")
        self.order_service.add_order(order)
        found = self.order_service.find_order_by_customer("Иван")
        self.assertIsNotNone(found)
        self.assertEqual(found.customer_name, "Иван")
    
    def test_serialize_deserialize_order(self):
        order = Order(customer_name="Тест")
        product = Product(name="Товар", price=100.0, quantity=2)
        order.add_item(product)
        
        serialized = self.order_service._serialize_order(order)
        self.assertEqual(serialized['customer_name'], "Тест")
        self.assertEqual(len(serialized['items']), 1)
        self.assertEqual(serialized['items'][0]['name'], "Товар")
        
        deserialized = self.order_service._deserialize_order(serialized)
        self.assertEqual(deserialized.customer_name, "Тест")
        self.assertEqual(len(deserialized.items), 1)

if __name__ == '__main__':
    unittest.main()
