from abc import ABC, abstractmethod

class OrderItem(ABC):
    """Абстрактный класс для элементов заказа"""
    
    @abstractmethod
    def calculate_total(self) -> float:
        """Расчет общей стоимости элемента"""
        pass
    
    @abstractmethod
    def get_weight(self) -> float:
        """Получить вес элемента (в кг). Для цифровых товаров - 0"""
        pass
    
    @classmethod
    @abstractmethod
    def from_string(cls, item_string: str):
        """Создание элемента из строки"""
        pass
