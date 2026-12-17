# Точка входа ИС "OrderService" (Версия 1.2.1 / 1.3.x)
import json
from services.exporter import generate_revenue_report


def main():
    with open("data/orders.json", "r", encoding="utf-8") as f:
        orders = json.load(f)

    # Проверка обработки пустого списка (не должна падать)
    empty_check = generate_revenue_report([])
    print("Проверка пустого списка:", empty_check)

    report = generate_revenue_report(orders)
    print("Сводный отчет по выручке:", report)


if __name__ == "__main__":
    main()
