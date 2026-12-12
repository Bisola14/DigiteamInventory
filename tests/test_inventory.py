import io
import tempfile
import unittest
from pathlib import Path
from decimal import Decimal
from inventory import Inventory
from product import Product, filter_products, totals, export_to_excel

def product(**overrides):
    values = dict(name='Sensor', manufacturer='Demo', type_number='S-100', project='Lab',
                  order_processor='Demo User', date_of_purchase='2024-05-10', storage_period=3,
                  value_before_tax='10.05', tax_rate='10', location='Office')
    return Product(**(values | overrides))

class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / 'inventory.sqlite3'
        self.store = Inventory(self.path)

    def tearDown(self):
        self.temp.cleanup()

    def test_create_and_persist(self):
        self.store.add(product())
        self.assertEqual(Inventory(self.path).get('s-100').name, 'Sensor')

    def test_duplicate_type_number(self):
        self.store.add(product())
        with self.assertRaises(ValueError):
            self.store.add(product(type_number='s-100'))

    def test_update_and_delete(self):
        self.store.add(product())
        self.store.update('S-100', product(location='Workshop'))
        self.assertEqual(self.store.get('S-100').location, 'Workshop')
        self.assertTrue(self.store.delete('S-100'))
        self.assertFalse(self.store.delete('S-100'))

    def test_value_and_tax_rounding(self):
        self.assertEqual(product().taxable_value, Decimal('11.06'))

    def test_invalid_numeric_input(self):
        for value in ('NaN','Infinity','-1'):
            with self.subTest(value=value), self.assertRaises(ValueError):
                product(value_before_tax=value)

    def test_invalid_date(self):
        with self.assertRaises(ValueError):
            product(date_of_purchase='2024-02-30')

    def test_filter_sort_and_summary(self):
        items = [product(), product(name='Cable', type_number='C-1', value_before_tax='5', location='Workshop')]
        self.assertEqual(filter_products(items, 'SENSOR'), [items[0]])
        self.assertEqual(filter_products(items, location='Workshop'), [items[1]])
        self.assertEqual(filter_products(items, sort='value'), items)
        self.assertEqual(totals(items)['after_tax'], Decimal('16.56'))

    def test_export_excel(self):
        from openpyxl import load_workbook
        output = io.BytesIO()
        export_to_excel([product(name='=1+1')], output)
        output.seek(0)
        sheet = load_workbook(output).active
        self.assertEqual(sheet['A1'].value, 'Name')
        self.assertEqual(sheet['A2'].data_type, 's')
        self.assertEqual(sheet['J2'].value, 11.06)

if __name__ == '__main__':
    unittest.main()
