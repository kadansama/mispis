from typing import List
from .order_item import OrderItem
from .discount import DiscountStrategy, NoDiscount
from .enums import OrderStatus

class Order:
    def __init__(self, customer_name: str, discount: DiscountStrategy = None):
        self._customer_name = customer_name
        self._items: List[OrderItem] = []
        self._status: OrderStatus = OrderStatus.NEW
        self._discount = discount or NoDiscount()

    @property
    def customer_name(self):
        return self._customer_name

    @property
    def items(self):
        return self._items

    @property
    def materials(self):
        return self._items

    @property
    def status(self):
        return self._status

    @status.setter
    def status(self, value):
        if not isinstance(value, OrderStatus):
            raise ValueError("Статус должен быть OrderStatus")
        self._status = value

    @property
    def discount(self):
        return self._discount

    @discount.setter
    def discount(self, value: DiscountStrategy):
        if not isinstance(value, DiscountStrategy):
            raise ValueError("Скидка должна быть DiscountStrategy")
        self._discount = value

    def add_item(self, item: OrderItem):
        if not isinstance(item, OrderItem):
            raise ValueError("Элемент должен наследоваться от OrderItem")
        self._items.append(item)

    def add_material(self, item: OrderItem):
        self.add_item(item)

    def remove_item(self, index: int):
        if 0 <= index < len(self._items):
            self._items.pop(index)

    def get_total_weight(self) -> float:
        return sum(item.get_weight() for item in self._items)

    def calculate_total(self) -> float:
        base = sum(item.calculate_total() for item in self._items)
        return self._discount.apply(base)

    def get_item_breakdown(self) -> List[dict]:
        breakdown = []
        for item in self._items:
            breakdown.append({
                "name": item.name,
                "quantity": item.quantity,
                "unit_price": item.price_per_unit if hasattr(item, 'price_per_unit') else item.price,
                "total": item.calculate_total(),
                "type": item.__class__.__name__
            })
        return breakdown

    def __repr__(self):
        total = self.calculate_total()
        return f"<Заказ {self._customer_name}, {len(self._items)} товаров, всего={total:.2f} руб.>"
