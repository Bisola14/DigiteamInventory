import tempfile
import unittest
from pathlib import Path
try:
    from flask_app.app import create_app
except ModuleNotFoundError as exc:
    if exc.name != 'flask':
        raise
    create_app = None

@unittest.skipIf(create_app is None, 'Flask dependency not installed')
class WebTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.app = create_app(Path(self.tmp.name)/'test.sqlite3')
        self.client = self.app.test_client()
        self.client.get('/')
        with self.client.session_transaction() as session:
            self.token = session['csrf_token']
        self.record = {'name':'Sensor','manufacturer':'Demo','type_number':'S-1','project':'Lab',
                       'order_processor':'Demo','date_of_purchase':'2024-05-10','storage_period':'3',
                       'value_before_tax':'10','tax_rate':'10','location':'Office','csrf_token':self.token}

    def tearDown(self):
        self.tmp.cleanup()

    def test_add_api_filter_export_and_delete(self):
        self.assertEqual(self.client.post('/add', data=self.record).status_code,302)
        self.assertEqual(self.client.get('/api/products?q=Sensor').json[0]['Taxable Value'],11)
        self.assertEqual(self.client.get('/api/products?location=Other').json,[])
        self.assertEqual(self.client.get('/export').status_code,200)
        self.assertEqual(self.client.get('/delete/S-1').status_code,405)
        self.assertEqual(self.client.post('/delete/S-1',data={'csrf_token':self.token}).status_code,302)
        self.assertEqual(self.client.get('/api/products').json,[])

    def test_reject_missing_csrf_and_invalid_value(self):
        self.assertEqual(self.client.post('/add',data={}).status_code,400)
        self.assertEqual(self.client.post('/add',data=self.record|{'value_before_tax':'-1'}).status_code,400)

    def test_edit_date_and_location(self):
        self.client.post('/add', data=self.record)
        self.assertEqual(self.client.post('/modify/S-1',data=self.record|{'location':'Workshop'}).status_code,302)
        self.assertEqual(self.client.get('/api/products').json[0]['Location'],'Workshop')
