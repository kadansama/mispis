from typing import List
from .order import Order

class Project:
    def __init__(self, name: str):
        self._name = name
        self._orders: List[Order] = []

    @property
    def name(self):
        return self._name

    @property
    def orders(self):
        return self._orders

    def add_order(self, order: Order):
        self._orders.append(order)

    def total_project_cost(self):
        return sum(order.calculate_total() for order in self._orders)

    def __len__(self):
        return len(self._orders)

    def __repr__(self):
        return f"<Проект {self._name}, {len(self._orders)} заказов, всего={self.total_project_cost():.2f}>"
