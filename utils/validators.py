def validate_price(price: float) -> float:
    try:
        price = float(price)
        if price < 0:
            raise ValueError("Цена не может быть отрицательной")
        if not (-float('inf') < price < float('inf')):
            raise ValueError("Цена должна быть конечным числом")
        return price
    except (TypeError, ValueError) as e:
        raise ValueError(f"Недействительная цена: {e}")

def validate_quantity(quantity: int) -> int:
    try:
        quantity = int(quantity)
        if quantity <= 0:
            raise ValueError("Количество должно быть больше нуля")
        return quantity
    except (TypeError, ValueError) as e:
        raise ValueError(f"Недействительное количество: {e}")

def validate_discount_percent(percent: float) -> float:
    try:
        percent = float(percent)
        if not (0 <= percent <= 100):
            raise ValueError("Процент должен быть от 0 до 100")
        return percent
    except (TypeError, ValueError) as e:
        raise ValueError(f"Недействительный процент скидки: {e}")

def validate_discount_value(value: float, base_amount: float) -> float:
    try:
        value = float(value)
        if value < 0:
            raise ValueError("Скидка не может быть отрицательной")
        if value > base_amount:
            raise ValueError(f"Скидка не может быть больше {base_amount}€")
        return value
    except (TypeError, ValueError) as e:
        raise ValueError(f"Недействительная скидка: {e}")
