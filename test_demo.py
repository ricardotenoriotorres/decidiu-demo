import unittest
from app import app


class DemoTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()
        self.client.get("/login")

    def post(self, path, **data):
        with self.client.session_transaction() as state:
            data["csrf"] = state["csrf"]
        return self.client.post(path, data=data)

    def test_access(self):
        self.assertEqual(self.client.get("/").status_code, 302)
        self.assertEqual(self.client.get("/relatorio.csv").status_code, 302)
        self.assertEqual(self.post("/login", user="gestao", password="x").status_code, 401)

    def test_privacy_headers(self):
        res = self.client.get("/login")
        self.assertIn("no-store", res.headers["Cache-Control"])
        self.assertEqual(res.headers["X-Frame-Options"], "DENY")
        self.assertIn("script-src 'none'", res.headers["Content-Security-Policy"])
        self.assertEqual(self.client.get("/login", base_url="http://example.invalid").status_code, 400)

    def test_consulta(self):
        self.post("/login", user="consulta", password="VerDemo!26")
        self.assertEqual(self.post("/edit/1", amount=2).status_code, 403)
        self.assertIn("35", self.client.get("/").text)
        self.assertEqual(len(self.client.get("/relatorio.csv").text.splitlines()), 7)
        self.assertEqual(len(self.client.get("/relatorio.csv",
                         query_string={"area": "Unidade Ipê"}).text.splitlines()), 3)

    def test_gestao(self):
        self.post("/login", user="gestao", password="EstoqueDemo!26")
        self.assertEqual(self.client.post("/edit/1").status_code, 400)
        self.assertEqual(self.post("/edit/1", amount=-1).status_code, 400)
        self.assertEqual(self.post("/edit/1", amount=10000).status_code, 400)
        original = self.client.get("/relatorio.csv").data
        self.assertEqual(self.post("/edit/1", amount=1).status_code, 302)
        self.assertNotEqual(self.client.get("/relatorio.csv").data, original)
        self.assertEqual(self.client.get("/").status_code, 200)
        self.post("/logout")
        self.client.get("/login")
        self.post("/login", user="gestao", password="EstoqueDemo!26")
        self.assertEqual(self.client.get("/relatorio.csv").data, original)


if __name__ == "__main__":
    unittest.main()

