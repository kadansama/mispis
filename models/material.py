from .order_item import OrderItem
from utils.validators import validate_price, validate_quantity

class Material(OrderItem):
    def __init__(self, name: str, quantity: int, unit_price: float):
        validate_quantity(quantity)
        validate_price(unit_price)
        self._name = name
        self._quantity = quantity
        self._unit_price = unit_price

    @property
    def name(self):
        return self._name

    @property
    def quantity(self):
        return self._quantity

    @quantity.setter
    def quantity(self, value):
        validate_quantity(value)
        self._quantity = value

    @property
    def unit_price(self):
        return self._unit_price

    @unit_price.setter
    def unit_price(self, value):
        validate_price(value)
        self._unit_price = value

    @property
    def price(self):
        """Совместимость с Product"""
        return self._unit_price

    @property
    def price_per_unit(self):
        """Совместимость с Service"""
        return self._unit_price

    def calculate_total(self) -> float:
        """Расчет общей стоимости материала"""
        return self._quantity * self._unit_price

    def get_weight(self) -> float:
        """Материалы считаются физическими (вес не учитывается в базовом классе)"""
        return 0.0

    def total_cost(self):
        """Альтернативное имя для совместимости"""
        return self.calculate_total()

    @classmethod
    def from_string(cls, item_string: str):
        """Создание Material из строки формата 'name,quantity,unit_price'"""
        parts = item_string.split(',')
        return cls(
            name=parts[0].strip(),
            quantity=int(parts[1].strip()),
            unit_price=float(parts[2].strip())
        )

    def __repr__(self):
        return f"<Материал {self._name} x{self._quantity} @ {self._unit_price}€>"
