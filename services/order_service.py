from typing import List, Optional
import json
import threading
from models.order import Order
from models.product import Product
from models.digital_product import DigitalProduct
from models.service import Service
from models.material import Material
from models.discount import PercentageDiscount, FixedDiscount, NoDiscount
from services.persistence_service import PersistenceService
from services.logger_service import LoggerService
from services.csv_export_service import CSVExportService

class OrderService:
    def __init__(self,
                 persistence: PersistenceService,
                 logger: LoggerService,
                 csv_exporter: CSVExportService):
        self._persistence = persistence
        self._logger = logger
        self._csv_exporter = csv_exporter
        self._orders: List[Order] = []
        self._lock = threading.Lock()

    def load_orders(self):
        try:
            self._logger.log("=== НАЧАЛО ЗАГРУЗКИ ЗАКАЗОВ ===")
            data = self._persistence.load_orders()
            self._logger.log(f"Прочитано из JSON: {len(data)} заказов")
            
            self._orders = []
            
            for idx, order_data in enumerate(data):
                self._logger.log(f"--- Обработка заказа #{idx} ---")
                
                try:
                    order = self._deserialize_order(order_data)
                    if order:
                        self._orders.append(order)
                        self._logger.log(f"✓ Заказ #{idx} загружен: {order.customer_name}, товаров: {len(order.items)}")
                    else:
                        self._logger.log(f"✗ Заказ #{idx} вернул None", level="WARNING")
                except Exception as e:
                    self._logger.log(f"✗ Ошибка заказа #{idx}: {e}", level="ERROR")
                    import traceback
                    self._logger.log(traceback.format_exc(), level="ERROR")
            
            self._logger.log(f"=== ИТОГО ЗАГРУЖЕНО: {len(self._orders)} заказов ===")
        except Exception as e:
            self._logger.log(f"КРИТИЧЕСКАЯ ОШИБКА загрузки: {e}", level="ERROR")
            import traceback
            self._logger.log(traceback.format_exc(), level="ERROR")
            self._orders = []

    def save_orders(self):
        def _save():
            try:
                self._logger.log(f"=== СОХРАНЕНИЕ {len(self._orders)} заказов ===")
                orders_data = []
                
                for idx, order in enumerate(self._orders):
                    try:
                        serialized = self._serialize_order(order)
                        orders_data.append(serialized)
                        self._logger.log(f"✓ Заказ #{idx} сериализован: {order.customer_name}")
                    except Exception as e:
                        self._logger.log(f"✗ Ошибка сериализации заказа #{idx}: {e}", level="ERROR")
                
                self._logger.log(f"Сохраняю {len(orders_data)} заказов в JSON")
                self._persistence.save_orders(orders_data)
                self._logger.log(f"✓ Сохранено успешно")
            except Exception as e:
                self._logger.log(f"✗ Ошибка сохранения: {e}", level="ERROR")
        
        thread = threading.Thread(target=_save, daemon=True)
        thread.start()

    def add_order(self, order: Order):
        with self._lock:
            self._logger.log(f"Добавляю заказ: {order.customer_name}")
            self._orders.append(order)
        self.save_orders()
        self._logger.log(f"Заказ добавлен. Всего заказов: {len(self._orders)}")

    def get_orders(self) -> List[Order]:
        with self._lock:
            return list(self._orders)

    def find_order_by_customer(self, customer_name: str) -> Optional[Order]:
        with self._lock:
            for o in self._orders:
                if getattr(o, "customer_name", None) == customer_name:
                    return o
        return None

    def update_order(self, order: Order):
        self._logger.log(f"Обновляю заказ: {order.customer_name}")
        self.save_orders()

    def _serialize_order(self, order: Order) -> dict:
        items_data = []
        for item in order.items:
            items_data.append(self._serialize_item(item))
        
        return {
            "customer_name": order.customer_name,
            "status": order.status.value,
            "discount": self._serialize_discount(order.discount),
            "items": items_data,
            "tasks": []
        }

    def _serialize_item(self, item) -> dict:
        item_type = item.__class__.__name__
        
        data = {
            "type": item_type,
            "name": item.name,
            "quantity": item.quantity,
        }
        
        if item_type == "Product":
            data["price"] = item.price
            data["weight_kg"] = item.weight_kg
        elif item_type == "Service":
            data["price_per_unit"] = item.price_per_unit
            data["unit_type"] = item.unit_type
        elif item_type == "Material":
            data["unit_price"] = item.unit_price
        
        return data

    def _serialize_discount(self, discount) -> dict:
        discount_type = discount.__class__.__name__
        
        if discount_type == "NoDiscount":
            return {"type": "NoDiscount"}
        elif discount_type == "PercentageDiscount":
            return {"type": "PercentageDiscount", "percent": discount.percent}
        
        return {"type": "NoDiscount"}

    def _deserialize_order(self, order_data: dict) -> Optional[Order]:
        try:
            if not isinstance(order_data, dict):
                raise TypeError(f"order_data должен быть dict, получен {type(order_data)}")
                
            customer_name = order_data.get("customer_name", "Unknown")
            
            discount_data = order_data.get("discount", {})
            discount = self._deserialize_discount(discount_data)
            
            order = Order(customer_name=customer_name, discount=discount)
            
            items_data = order_data.get("items", [])
            for item_data in items_data:
                item = self._deserialize_item(item_data)
                if item:
                    order.add_item(item)
            
            return order
        except Exception as e:
            self._logger.log(f"Ошибка десериализации заказа: {e}", level="ERROR")
            return None

    def _deserialize_item(self, item_data: dict):
        try:
            item_type = item_data.get("type")
            name = item_data.get("name", "")
            quantity = item_data.get("quantity", 1)
            
            if item_type == "Product":
                price = item_data.get("price", 0.0)
                weight_kg = item_data.get("weight_kg", 0.0)
                return Product(name=name, price=price, quantity=quantity, weight_kg=weight_kg)
            
            elif item_type == "Service":
                price_per_unit = item_data.get("price_per_unit", 0.0)
                unit_type = item_data.get("unit_type", "час")
                return Service(name=name, price_per_unit=price_per_unit, quantity=quantity, unit_type=unit_type)
            
            elif item_type == "Material":
                unit_price = item_data.get("unit_price", 0.0)
                return Material(name=name, quantity=quantity, unit_price=unit_price)
            
            return None
        except Exception as e:
            self._logger.log(f"Ошибка десериализации товара: {e}", level="ERROR")
            return None

    def _deserialize_discount(self, discount_data: dict):
        try:
            discount_type = discount_data.get("type", "NoDiscount")
            
            if discount_type == "PercentageDiscount":
                percent = discount_data.get("percent", 0.0)
                return PercentageDiscount(percent)
            
            return NoDiscount()
        except Exception:
            return NoDiscount()

    def export_orders_csv(self):
        def _export():
            orders_data = []
            for order in self._orders:
                items = []
                for item in order.items:
                    items.append({
                        "name": getattr(item, "name", ""),
                        "type": item.__class__.__name__,
                        "quantity": getattr(item, "quantity", 0),
                        "unit_price": getattr(item, "price_per_unit", getattr(item, "price", 0.0))
                    })
                orders_data.append({
                    "id": id(order),
                    "customer": getattr(order, "customer_name", ""),
                    "status": getattr(order, "status", ""),
                    "items": items
                })
            path = self._csv_exporter.export_orders(orders_data)
            self._logger.log(f"Экспортировано заказов в CSV: {path}")
            return path
        
        thread = threading.Thread(target=_export, daemon=True)
        thread.start()
