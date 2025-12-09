from .order_item import OrderItem
from utils.validators import validate_price, validate_quantity

class DigitalProduct(OrderItem):
    """Цифровой товар (без веса, мгновенная доставка)"""
    def __init__(self, name: str, price: float, quantity: int = 1):
        validate_price(price)
        validate_quantity(quantity)
        self._name = name
        self._price = price
        self._quantity = quantity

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

    def calculate_total(self) -> float:
        """Расчет стоимости"""
        return self._price * self._quantity

    def get_weight(self) -> float:
        """Цифровой товар не имеет веса"""
        return 0.0

    @classmethod
    def from_string(cls, item_string: str):
        """Создание DigitalProduct из строки: 'name,price,quantity'"""
        parts = item_string.split(',')
        return cls(
            name=parts[0].strip(),
            price=float(parts[1].strip()),
            quantity=int(parts[2].strip()) if len(parts) > 2 else 1
        )

    def __repr__(self):
        return f"<Цифровой {self._name} x{self._quantity} @ {self._price}€>"
