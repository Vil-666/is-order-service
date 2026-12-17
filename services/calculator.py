# Модуль расчета стоимости заказа ИС "OrderService" (Версия 1.2.1 — hotfix)

VAT_RATE = 0.20  # НДС 20%
DISCOUNT_THRESHOLD = 5000
DISCOUNT_RATE = 0.10


def calculate_order_total(order: dict) -> float:
    """
    Рассчитывает итоговую стоимость заказа с учетом скидки и НДС.
    По ТЗ:
    1. Скидка 10% применяется, если сумма товаров > 5000 руб.
    2. НДС 20% начисляется ПОСЛЕ применения скидки.
    3. Отрицательные цены товаров недопустимы (ValueError).
    4. Пустой список товаров → 0.0
    """
    items = order.get("items", [])
    subtotal = 0.0

    for item in items:
        price = item.get("price", 0)
        qty = item.get("qty", 0)
        if price < 0:
            raise ValueError(f"Некорректная (отрицательная) цена товара: {price}")
        subtotal += price * qty

    # Сначала клиентская скидка 10%
    total = subtotal
    if subtotal > DISCOUNT_THRESHOLD:
        total = subtotal * (1 - DISCOUNT_RATE)

    # НДС начисляется ПОСЛЕ скидки
    total_with_vat = total * (1 + VAT_RATE)

    return round(total_with_vat, 2)

