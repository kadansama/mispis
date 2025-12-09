import unittest
from models.discount import NoDiscount, PercentageDiscount, FixedDiscount

class TestNoDiscount(unittest.TestCase):
    
    def setUp(self):
        self.discount = NoDiscount()
    
    def test_no_discount_apply(self):
        self.assertEqual(self.discount.apply(100.0), 100.0)
        self.assertEqual(self.discount.apply(0.0), 0.0)
        self.assertEqual(self.discount.apply(999.99), 999.99)

class TestPercentageDiscount(unittest.TestCase):
    
    def setUp(self):
        self.discount = PercentageDiscount(10)
    
    def test_percentage_discount_apply(self):
        self.assertEqual(self.discount.apply(100.0), 90.0)
        self.assertEqual(self.discount.apply(200.0), 180.0)
        self.assertEqual(self.discount.apply(0.0), 0.0)
    
    def test_percentage_discount_zero(self):
        discount = PercentageDiscount(0)
        self.assertEqual(discount.apply(100.0), 100.0)
    
    def test_percentage_discount_max(self):
        discount = PercentageDiscount(100)
        self.assertEqual(discount.apply(100.0), 0.0)

class TestFixedDiscount(unittest.TestCase):
    
    def setUp(self):
        self.discount = FixedDiscount(20)
    
    def test_fixed_discount_apply(self):
        self.assertEqual(self.discount.apply(100.0), 80.0)
        self.assertEqual(self.discount.apply(50.0), 30.0)
    
    def test_fixed_discount_exceeds_amount(self):
        self.assertEqual(self.discount.apply(10.0), 0.0)
    
    def test_fixed_discount_zero(self):
        discount = FixedDiscount(0)
        self.assertEqual(discount.apply(100.0), 100.0)

if __name__ == '__main__':
    unittest.main()
