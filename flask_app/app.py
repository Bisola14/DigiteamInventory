"""Flask dashboard for the inventory."""
import io
import os
from pathlib import Path
import secrets
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from flask import Flask, abort, flash, jsonify, redirect, render_template, request, send_file, session, url_for
from inventory import Inventory
from product import FIELDS, Product, export_to_excel, filter_products, totals


def create_app(database=None):
    app = Flask(__name__)
    app.config.update(SECRET_KEY=os.environ.get('SECRET_KEY') or secrets.token_hex(32),
                      MAX_CONTENT_LENGTH=32768, SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE='Lax')
    store = Inventory(database)

    @app.context_processor
    def csrf_context():
        return {'csrf_token': session.setdefault('csrf_token', secrets.token_hex(32))}

    @app.before_request
    def protect_forms():
        if request.method == 'POST':
            token = session.get('csrf_token', '')
            if not token or not secrets.compare_digest(token.encode(), request.form.get('csrf_token', '').encode()):
                abort(400, 'Invalid form token.')

    def selected():
        all_products = store.list()
        query, location, sort = (request.args.get('q', ''), request.args.get('location', ''), request.args.get('sort', 'name'))
        return all_products, filter_products(all_products, query, location, sort), query, location, sort

    @app.get('/')
    def index():
        all_products, products, query, location, sort = selected()
        return render_template('index.html', products=products, summary=totals(products),
                               locations=sorted({p.location for p in all_products}), query=query, location=location, sort=sort)

    def form(product=None):
        editing = product is not None
        values = product.as_record() if editing else {}
        if request.method == 'POST':
            values = {key: request.form.get(key, '') for key in FIELDS}
            if editing:
                values['type_number'] = product.type_number
            try:
                record = Product(**values)
                if editing:
                    store.update(product.type_number, record)
                else:
                    store.add(record)
                flash('Product updated.' if editing else 'Product added.', 'success')
                return redirect(url_for('index'))
            except (ValueError, KeyError) as error:
                return render_template('modify_product.html' if editing else 'add_product.html', values=values, editing=editing, error=str(error)), 400
        return render_template('modify_product.html' if editing else 'add_product.html', values=values, editing=editing)

    @app.route('/add', methods=['GET', 'POST'])
    def add_product():
        return form()

    @app.route('/modify/<type_number>', methods=['GET', 'POST'])
    def modify_product(type_number):
        product = store.get(type_number)
        if not product:
            abort(404)
        return form(product)

    @app.post('/delete/<type_number>')
    def delete_product(type_number):
        if not store.delete(type_number):
            abort(404)
        flash('Product deleted.', 'success')
        return redirect(url_for('index'))

    @app.get('/export')
    def export():
        _, products, *_ = selected()
        output = io.BytesIO()
        export_to_excel(products, output)
        output.seek(0)
        return send_file(output, as_attachment=True, download_name='inventory.xlsx',
                         mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')

    @app.get('/api/products')
    def api_products():
        _, products, *_ = selected()
        return jsonify([p.to_dict() for p in products])

    return app


if __name__ == '__main__':
    create_app().run(host='127.0.0.1', port=int(os.environ.get('PORT', '5000')))
