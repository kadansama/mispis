from typing import List, Optional
import threading
from models.product import Product
from models.service import Service
from services.persistence_service import PersistenceService
from services.logger_service import LoggerService

class CatalogService:
    def __init__(self, logger: LoggerService, persistence: PersistenceService):
        self._logger = logger
        self._persistence = persistence
        self._products: List[Product] = []
        self._services: List[Service] = []
        self._lock = threading.Lock()

    def load_catalog(self):
        try:
            self._logger.log("=== ЗАГРУЗКА КАТАЛОГА ===")
            data = self._persistence.load_catalog()
            
            with self._lock:
                self._products = []
                self._services = []
            
            products_data = data.get("products", [])
            for idx, p_data in enumerate(products_data):
                try:
                    product = Product(
                        name=p_data.get("name", ""),
                        price=p_data.get("price", 0.0),
                        quantity=1,
                        weight_kg=p_data.get("weight_kg", 0.0)
                    )
                    with self._lock:
                        self._products.append(product)
                    self._logger.log(f"✓ Товар загружен: {product.name}")
                except Exception as e:
                    self._logger.log(f"✗ Ошибка загрузки товара #{idx}: {e}", level="ERROR")
            
            services_data = data.get("services", [])
            for idx, s_data in enumerate(services_data):
                try:
                    service = Service(
                        name=s_data.get("name", ""),
                        price_per_unit=s_data.get("price_per_unit", 0.0),
                        quantity=1,
                        unit_type=s_data.get("unit_type", "час")
                    )
                    with self._lock:
                        self._services.append(service)
                    self._logger.log(f"✓ Услуга загружена: {service.name}")
                except Exception as e:
                    self._logger.log(f"✗ Ошибка загрузки услуги #{idx}: {e}", level="ERROR")
            
            self._logger.log(f"✓ Каталог загружен: {len(self._products)} товаров, {len(self._services)} услуг")
        except Exception as e:
            self._logger.log(f"✗ Ошибка загрузки каталога: {e}", level="ERROR")

    def save_catalog(self):
        def _save():
            try:
                self._logger.log(f"=== СОХРАНЕНИЕ КАТАЛОГА ===")
                
                products_data = []
                for product in self._products:
                    products_data.append({
                        "name": product.name,
                        "price": product.price,
                        "weight_kg": product.weight_kg
                    })
                
                services_data = []
                for service in self._services:
                    services_data.append({
                        "name": service.name,
                        "price_per_unit": service.price_per_unit,
                        "unit_type": service.unit_type
                    })
                
                data = {
                    "products": products_data,
                    "services": services_data
                }
                
                self._persistence.save_catalog(data)
                self._logger.log(f"✓ Каталог сохранен: {len(products_data)} товаров, {len(services_data)} услуг")
            except Exception as e:
                self._logger.log(f"✗ Ошибка сохранения каталога: {e}", level="ERROR")
        
        thread = threading.Thread(target=_save, daemon=True)
        thread.start()

    def add_product(self, product: Product):
        with self._lock:
            self._products.append(product)
        self.save_catalog()
        self._logger.log(f"✓ Товар добавлен в каталог: {product.name}")

    def get_products(self) -> List[Product]:
        with self._lock:
            return list(self._products)

    def remove_product(self, index: int):
        with self._lock:
            if 0 <= index < len(self._products):
                product = self._products.pop(index)
        self.save_catalog()
        self._logger.log(f"✓ Товар удален: {product.name}")

    def get_product_by_name(self, name: str) -> Optional[Product]:
        with self._lock:
            for p in self._products:
                if p.name == name:
                    return p
        return None

    def add_service(self, service: Service):
        with self._lock:
            self._services.append(service)
        self.save_catalog()
        self._logger.log(f"✓ Услуга добавлена в каталог: {service.name}")

    def get_services(self) -> List[Service]:
        with self._lock:
            return list(self._services)

    def remove_service(self, index: int):
        with self._lock:
            if 0 <= index < len(self._services):
                service = self._services.pop(index)
        self.save_catalog()
        self._logger.log(f"✓ Услуга удалена: {service.name}")

    def get_service_by_name(self, name: str) -> Optional[Service]:
        with self._lock:
            for s in self._services:
                if s.name == name:
                    return s
        return None

    def get_catalog_stats(self) -> dict:
        with self._lock:
            return {
                "products_count": len(self._products),
                "services_count": len(self._services),
                "total_items": len(self._products) + len(self._services)
            }
