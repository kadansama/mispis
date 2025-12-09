import unittest
from utils.validators import validate_price, validate_quantity, validate_discount_percent, validate_discount_value

class TestValidators(unittest.TestCase):
    
    def test_validate_price_positive(self):
        self.assertEqual(validate_price(100.0), 100.0)
        self.assertEqual(validate_price(0.0), 0.0)
        self.assertEqual(validate_price(0.01), 0.01)
    
    def test_validate_price_negative(self):
        with self.assertRaises(ValueError):
            validate_price(-10.0)
    
    def test_validate_price_invalid(self):
        with self.assertRaises(ValueError):
            validate_price("invalid")
    
    def test_validate_quantity_positive(self):
        self.assertEqual(validate_quantity(1), 1)
        self.assertEqual(validate_quantity(100), 100)
    
    def test_validate_quantity_zero(self):
        with self.assertRaises(ValueError):
            validate_quantity(0)
    
    def test_validate_quantity_negative(self):
        with self.assertRaises(ValueError):
            validate_quantity(-5)
    
    def test_validate_discount_percent_valid(self):
        self.assertEqual(validate_discount_percent(0), 0.0)
        self.assertEqual(validate_discount_percent(50), 50.0)
        self.assertEqual(validate_discount_percent(100), 100.0)
    
    def test_validate_discount_percent_invalid(self):
        with self.assertRaises(ValueError):
            validate_discount_percent(-10)
        with self.assertRaises(ValueError):
            validate_discount_percent(150)
    
    def test_validate_discount_value_valid(self):
        self.assertEqual(validate_discount_value(10, 100), 10.0)
        self.assertEqual(validate_discount_value(0, 100), 0.0)
        self.assertEqual(validate_discount_value(100, 100), 100.0)
    
    def test_validate_discount_value_exceeds_base(self):
        with self.assertRaises(ValueError):
            validate_discount_value(150, 100)

if __name__ == '__main__':
    unittest.main()
