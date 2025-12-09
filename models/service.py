from .order_item import OrderItem
from utils.validators import validate_price, validate_quantity

class Service(OrderItem):
    def __init__(self, name: str, price_per_unit: float, quantity: int = 1, unit_type: str = "час"):
        validate_price(price_per_unit)
        validate_quantity(quantity)
        self._name = name
        self._price_per_unit = price_per_unit
        self._quantity = quantity
        self._unit_type = unit_type

    @property
    def name(self):
        return self._name

    @property
    def price_per_unit(self):
        return self._price_per_unit

    @price_per_unit.setter
    def price_per_unit(self, value):
        validate_price(value)
        self._price_per_unit = value

    @property
    def quantity(self):
        return self._quantity

    @quantity.setter
    def quantity(self, value):
        validate_quantity(value)
        self._quantity = value

    @property
    def unit_type(self):
        return self._unit_type

    def calculate_total(self) -> float:
        return self._price_per_unit * self._quantity

    def get_weight(self) -> float:
        return 0.0

    @classmethod
    def from_string(cls, item_string: str):
        parts = item_string.split(',')
        return cls(
            name=parts[0].strip(),
            price_per_unit=float(parts[1].strip()),
            quantity=int(parts[2].strip()) if len(parts) > 2 else 1,
            unit_type=parts[3].strip() if len(parts) > 3 else "час"
        )

    def __repr__(self):
        return f"<Услуга {self._name} x{self._quantity} {self._unit_type} @ {self._price_per_unit}руб.>"
