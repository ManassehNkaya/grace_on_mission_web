import os
import sqlite3
import tempfile
import unittest
from fastapi.testclient import TestClient
from app import create_app


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = os.path.join(self.tmp.name, 'test.db')
        self.client_context = TestClient(create_app('sqlite:///' + self.path))
        self.client = self.client_context.__enter__()
        self.data = {'name':'Test Visitor','email':'visitor@example.com','topic':'prayer',
                     'message':'Please pray for my family.', 'consent':True, 'website':''}

    def tearDown(self):
        self.client_context.__exit__(None,None,None)
        self.tmp.cleanup()

    def count(self):
        with sqlite3.connect(self.path) as db:
            return db.execute('SELECT COUNT(*) FROM contacts').fetchone()[0]

    def test_storage_and_private_read_boundary(self):
        self.assertEqual(self.client.post('/api/contact',json=self.data).status_code,201)
        with sqlite3.connect(self.path) as db:
            self.assertEqual(db.execute('SELECT topic,message FROM contacts').fetchone(),('prayer',self.data['message']))
        self.assertEqual(self.client.get('/api/contact').status_code,405)
        self.assertEqual(self.client.get('/api/health').json(),{'status':'ok'})

    def test_validation_origin_and_honeypot(self):
        for override in ({'consent':False},{'email':'invalid'},{'message':'short'},{'topic':'admin'}):
            self.assertEqual(self.client.post('/api/contact',json=self.data|override).status_code,422)
        self.assertEqual(self.client.post('/api/contact',json=self.data,headers={'Origin':'https://other.example'}).status_code,403)
        self.assertEqual(self.client.post('/api/contact',json=self.data|{'website':'spam'}).status_code,201)
        self.assertEqual(self.count(),0)

    def test_rate_limit_does_not_store_sixth_message(self):
        for _ in range(5):
            self.assertEqual(self.client.post('/api/contact',json=self.data).status_code,201)
        self.assertEqual(self.client.post('/api/contact',json=self.data).status_code,429)
        self.assertEqual(self.count(),5)

    def test_parameterized_values(self):
        self.assertEqual(self.client.post('/api/contact',json=self.data|{'name':"Robert'); DROP TABLE contacts;--"}).status_code,201)
        self.assertEqual(self.count(),1)

    def test_postgres_if_configured(self):
        url=os.environ.get('TEST_DATABASE_URL')
        if not url:
            self.skipTest('Set TEST_DATABASE_URL to an isolated PostgreSQL database for integration checks')
        with TestClient(create_app(url)) as client:
            self.assertEqual(client.get('/api/health').status_code,200)
            self.assertEqual(client.post('/api/contact',json=self.data).status_code,201)


if __name__=='__main__':
    unittest.main()
