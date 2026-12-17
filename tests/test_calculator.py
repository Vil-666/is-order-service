# Модульные тесты для ИС "OrderService"
import unittest
from services.calculator import calculate_order_total
from services.exporter import generate_revenue_report


class TestCalculator(unittest.TestCase):

    def test_empty_order(self):
        """Пустой список товаров → 0.0"""
        order = {"id": 1, "status": "completed", "items": [], "promo": None}
        self.assertEqual(calculate_order_total(order), 0.0)

    def test_canceled_order_not_in_revenue(self):
        """Отменённые заказы не учитываются в отчёте"""
        orders = [
            {
                "id": 102,
                "status": "canceled",
                "items": [{"name": "Монитор", "price": 18000, "qty": 2}],
                "promo": None
            }
        ]
        report = generate_revenue_report(orders)
        self.assertEqual(report["orders_processed"], 0)
        self.assertEqual(report["total_revenue"], 0.0)
        self.assertEqual(report["average_check"], 0.0)

    def test_discount_and_vat_order(self):
        """
        Порядок расчёта: сначала скидка 10% (если > 5000), затем НДС 20%.
        Пример: 6000 → скидка 10% = 5400 → +НДС 20% = 6480
        """
        order = {
            "id": 1,
            "status": "completed",
            "items": [{"name": "Товар", "price": 6000, "qty": 1}],
            "promo": None
        }
        # 6000 * 0.9 = 5400; 5400 * 1.2 = 6480
        self.assertEqual(calculate_order_total(order), 6480.0)

    def test_no_discount_below_threshold(self):
        """Сумма <= 5000 → скидка не применяется, только НДС"""
        order = {
            "id": 1,
            "status": "completed",
            "items": [{"name": "Клавиатура", "price": 3000, "qty": 1}],
            "promo": None
        }
        # 3000 * 1.2 = 3600
        self.assertEqual(calculate_order_total(order), 3600.0)

    def test_negative_price_raises_value_error(self):
        """Отрицательная цена → ValueError"""
        order = {
            "id": 105,
            "status": "completed",
            "items": [{"name": "Кабель", "price": -500, "qty": 1}],
            "promo": None
        }
        with self.assertRaises(ValueError):
            calculate_order_total(order)

    def test_promo_code_applied(self):
        """
        Промокод PROMO2026: доп. 15% от базовой суммы при сумме >= 10000.
        Пример: 45000 → скидка 10% = 40500 → промо 15% = 34425 → +НДС 20% = 41310
        """
        order = {
            "id": 101,
            "status": "completed",
            "items": [{"name": "Ноутбук", "price": 45000, "qty": 1}],
            "promo": "PROMO2026"
        }
        # 45000 * 0.9 = 40500
        # 40500 * 0.85 = 34425
        # 34425 * 1.2 = 41310
        self.assertEqual(calculate_order_total(order), 41310.0)

    def test_promo_not_applied_below_threshold(self):
        """Промокод не применяется, если сумма < 10000"""
        order = {
            "id": 1,
            "status": "completed",
            "items": [{"name": "Товар", "price": 8000, "qty": 1}],
            "promo": "PROMO2026"
        }
        # 8000 * 0.9 = 7200; 7200 * 1.2 = 8640 (промо не применяется)
        self.assertEqual(calculate_order_total(order), 8640.0)

    def test_empty_orders_list_no_crash(self):
        """Пустой список заказов не вызывает ZeroDivisionError"""
        report = generate_revenue_report([])
        self.assertEqual(report["orders_processed"], 0)
        self.assertEqual(report["total_revenue"], 0.0)
        self.assertEqual(report["average_check"], 0.0)

    def test_invalid_order_skipped_in_report(self):
        """Заказы с отрицательной ценой пропускаются в отчёте"""
        orders = [
            {
                "id": 105,
                "status": "completed",
                "items": [{"name": "Кабель", "price": -500, "qty": 1}],
                "promo": None
            },
            {
                "id": 104,
                "status": "completed",
                "items": [{"name": "Клавиатура", "price": 3000, "qty": 2}],
                "promo": None
            }
        ]
        report = generate_revenue_report(orders)
        # Только заказ 104: 6000 * 0.9 = 5400; 5400 * 1.2 = 6480
        self.assertEqual(report["orders_processed"], 1)
        self.assertEqual(report["total_revenue"], 6480.0)


if __name__ == "__main__":
    unittest.main()
