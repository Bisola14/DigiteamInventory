"""Inventory record validation, valuation and Excel reporting."""
from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

FIELDS = ('name', 'manufacturer', 'type_number', 'project', 'order_processor',
          'date_of_purchase', 'storage_period', 'value_before_tax', 'tax_rate', 'location')
CENT = Decimal('0.01')


def decimal_value(value, label, maximum):
    try:
        number = Decimal(str(value))
        if not number.is_finite() or not 0 <= number <= maximum:
            raise ValueError
        return number.quantize(CENT, rounding=ROUND_HALF_UP)
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError(f'{label} must be between 0 and {maximum}.') from None


class Product:
    def __init__(self, name, manufacturer, type_number, project, order_processor,
                 date_of_purchase, storage_period, value_before_tax, tax_rate, location):
        for field, value in zip(('name', 'manufacturer', 'type_number', 'project', 'order_processor', 'location'),
                                (name, manufacturer, type_number, project, order_processor, location)):
            value = str(value or '').strip()
            if not value or len(value) > 200:
                raise ValueError(f'{field.replace("_", " ").capitalize()} is required (max 200 characters).')
            setattr(self, field, value)
        if '/' in self.type_number or self.type_number in ('.', '..', 'add', 'export'):
            raise ValueError('Type number must not contain a slash or be a reserved identifier.')
        try:
            self.date_of_purchase = date.fromisoformat(str(date_of_purchase))
            if str(self.date_of_purchase) != str(date_of_purchase):
                raise ValueError
        except ValueError:
            raise ValueError('Purchase date must be YYYY-MM-DD.') from None
        try:
            self.storage_period = int(str(storage_period))
            if not 0 <= self.storage_period <= 100:
                raise ValueError
        except (ValueError, TypeError):
            raise ValueError('Storage period must be a whole number from 0 to 100.') from None
        self.value_before_tax = decimal_value(value_before_tax, 'Value before tax', 100000000)
        self.tax_rate = decimal_value(tax_rate, 'Tax rate', 100)

    @property
    def taxable_value(self):
        return (self.value_before_tax * (1 + self.tax_rate / 100)).quantize(CENT, rounding=ROUND_HALF_UP)

    def as_record(self):
        return {field: str(getattr(self, field)) for field in FIELDS}

    def to_dict(self):
        return dict(zip(EXPORT_COLUMNS, [
            self.name, self.manufacturer, self.type_number, self.project, self.order_processor,
            self.date_of_purchase.isoformat(), self.storage_period, float(self.value_before_tax),
            float(self.tax_rate), float(self.taxable_value), self.location]))


EXPORT_COLUMNS = ['Name', 'Manufacturer', 'Type Number', 'Project', 'Order Processor',
                  'Date of Purchase', 'Storage Period (years)', 'Value Before Tax',
                  'Tax Rate (%)', 'Taxable Value', 'Location']


def export_to_excel(products, filename='inventory.xlsx'):
    import pandas as pd
    def safe(value):
        if isinstance(value, str) and value.lstrip().startswith(('=', '+', '-', '@')):
            return "'" + value
        return value
    rows = [{key: safe(value) for key, value in p.to_dict().items()} for p in products]
    pd.DataFrame(rows, columns=EXPORT_COLUMNS).to_excel(filename, index=False, engine='openpyxl')


def totals(products):
    return {'count': len(products), 'before_tax': sum((p.value_before_tax for p in products), Decimal('0')),
            'after_tax': sum((p.taxable_value for p in products), Decimal('0'))}


def filter_products(products, query='', location='', sort='name'):
    query = query.strip().casefold()
    filtered = [p for p in products if (not location or p.location == location)
                and any(query in str(getattr(p, f)).casefold() for f in ('name', 'manufacturer', 'type_number', 'project', 'location'))]
    keys = {'name': lambda p: p.name.casefold(), 'location': lambda p: p.location.casefold(),
            'project': lambda p: p.project.casefold(), 'value': lambda p: -p.taxable_value,
            'purchase': lambda p: p.date_of_purchase}
    return sorted(filtered, key=keys.get(sort, keys['name']))
