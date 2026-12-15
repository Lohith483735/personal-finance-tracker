import tempfile
import unittest
from pathlib import Path
from app import create_app

class FinanceTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.app=create_app({"TESTING":True,"DATABASE":str(Path(self.tmp.name)/"test.db")})
        self.client=self.app.test_client()
        self.client.get("/")
        with self.client.session_transaction() as s:
            self.csrf=s["csrf"]
    def tearDown(self):
        self.tmp.cleanup()
    def add(self, **changes):
        data={"csrf":self.csrf,"day":"2026-12-01","kind":"expense","category":"Food","amount":"120.50","note":"Lunch"}
        data.update(changes)
        return self.client.post("/transaction",data=data)
    def test_dashboard(self):
        self.assertEqual(self.client.get("/").status_code,200)
    def test_create_and_export(self):
        self.assertEqual(self.add().status_code,302)
        self.assertIn(b"120.50",self.client.get("/export?month=2026-12").data)
    def test_update_delete(self):
        self.add()
        self.assertEqual(self.add(id="1",amount="200").status_code,302)
        self.assertIn(b"200.00",self.client.get("/export?month=2026-12").data)
        self.client.post("/delete/1",data={"csrf":self.csrf,"month":"2026-12"})
        self.assertNotIn(b"Food",self.client.get("/export?month=2026-12").data)
    def test_invalid_amount(self):
        self.assertEqual(self.add(amount="-5").status_code,400)
        self.assertEqual(self.add(amount="1.001").status_code,400)
    def test_csrf(self):
        self.assertEqual(self.add(csrf="").status_code,403)
    def test_budget(self):
        self.assertEqual(self.client.post("/budget",data={"csrf":self.csrf,"month":"2026-12","amount":"500"}).status_code,302)
        self.assertIn(b"500.00",self.client.get("/?month=2026-12").data)
