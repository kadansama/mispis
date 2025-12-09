from .order_item import OrderItem
from utils.validators import validate_price, validate_quantity

class Product(OrderItem):
    def __init__(self, name: str, price: float, quantity: int = 1, weight_kg: float = 0.0):
        validate_price(price)
        validate_quantity(quantity)
        self._name = name
        self._price = price
        self._quantity = quantity
        self._weight_kg = weight_kg

    @property
    def name(self):
        return self._name

    @property
    def price(self):
        return self._price

    @price.setter
    def price(self, value):
        validate_price(value)
        self._price = value

    @property
    def quantity(self):
        return self._quantity

    @quantity.setter
    def quantity(self, value):
        validate_quantity(value)
        self._quantity = value

    @property
    def weight_kg(self):
        return self._weight_kg

    def calculate_total(self) -> float:
        return self._price * self._quantity

    def get_weight(self) -> float:
        return self._weight_kg * self._quantity

    def total_cost(self):
        return self.calculate_total()

    @classmethod
    def from_string(cls, item_string: str):
        parts = item_string.split(',')
        return cls(
            name=parts[0].strip(),
            price=float(parts[1].strip()),
            quantity=int(parts[2].strip()) if len(parts) > 2 else 1,
            weight_kg=float(parts[3].strip()) if len(parts) > 3 else 0.0
        )

    def __repr__(self):
        return f"<Товар {self._name} x{self._quantity} @ {self._price}руб. ({self._weight_kg}kg)>"