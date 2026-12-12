"""Shared SQLite persistence for the web and command-line interfaces."""
from contextlib import closing
from pathlib import Path
import os
import sqlite3
from product import Product, FIELDS

DEFAULT_DB = Path(__file__).resolve().parent / 'data' / 'inventory.sqlite3'


class Inventory:
    def __init__(self, filename=None):
        self.filename = Path(filename or os.environ.get('INVENTORY_DB', DEFAULT_DB)).resolve()
        self.filename.parent.mkdir(parents=True, exist_ok=True)
        with closing(self.connect()) as db, db:
            db.execute('CREATE TABLE IF NOT EXISTS products (' +
                       ', '.join(f'{f} TEXT NOT NULL' + (' PRIMARY KEY COLLATE NOCASE' if f == 'type_number' else '') for f in FIELDS) + ')')

    def connect(self):
        db = sqlite3.connect(self.filename, timeout=10)
        db.row_factory = sqlite3.Row
        return db

    def list(self):
        with closing(self.connect()) as db:
            return [Product(**dict(row)) for row in db.execute('SELECT * FROM products')]

    def get(self, type_number):
        with closing(self.connect()) as db:
            row = db.execute('SELECT * FROM products WHERE type_number=?', (type_number,)).fetchone()
            return Product(**dict(row)) if row else None

    def add(self, product):
        try:
            with closing(self.connect()) as db, db:
                db.execute('INSERT INTO products (' + ', '.join(FIELDS) + ') VALUES (' +
                           ', '.join('?' for _ in FIELDS) + ')', tuple(product.as_record().values()))
        except sqlite3.IntegrityError:
            raise ValueError('A product with that type number already exists.') from None

    def update(self, type_number, product):
        if type_number.casefold() != product.type_number.casefold():
            raise ValueError('Type number cannot be changed.')
        with closing(self.connect()) as db, db:
            result = db.execute('UPDATE products SET ' + ', '.join(f'{f}=?' for f in FIELDS) +
                                ' WHERE type_number=?', (*product.as_record().values(), type_number))
            if not result.rowcount:
                raise KeyError(type_number)

    def delete(self, type_number):
        with closing(self.connect()) as db, db:
            return bool(db.execute('DELETE FROM products WHERE type_number=?', (type_number,)).rowcount)
