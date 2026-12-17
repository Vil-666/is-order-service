# Модуль расчета стоимости заказа ИС "OrderService" (Версия 1.2.1 / 1.3.0)

VAT_RATE = 0.20  # НДС 20%
DISCOUNT_THRESHOLD = 5000
DISCOUNT_RATE = 0.10
PROMO_CODE = "PROMO2026"
PROMO_THRESHOLD = 10000
PROMO_RATE = 0.15


def calculate_order_total(order: dict) -> float:
    """
    Рассчитывает итоговую стоимость заказа с учетом скидки, промокода и НДС.
    По ТЗ:
    1. Скидка 10% применяется, если сумма товаров > 5000 руб.
    2. Промокод PROMO2026 даёт доп. скидку 15% от базовой суммы при сумме >= 10000 руб.
    3. НДС 20% начисляется ПОСЛЕ применения всех скидок.
    4. Отрицательные цены товаров недопустимы (ValueError).
    5. Пустой список товаров → 0.0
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

    # Затем промокод PROMO2026 (15% от базовой суммы)
    promo = order.get("promo")
    if promo == PROMO_CODE and subtotal >= PROMO_THRESHOLD:
        total = total * (1 - PROMO_RATE)

    # НДС начисляется ПОСЛЕ всех скидок
    total_with_vat = total * (1 + VAT_RATE)

    return round(total_with_vat, 2)

