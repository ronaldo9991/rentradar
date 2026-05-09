import unittest
from fastapi.testclient import TestClient

from app.main import app


class VerificationApiTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_sync_verify_price_validation(self):
        payload = {
            "mode": "sync",
            "target_type": "price_validation",
            "input": {"area": "Indiranagar", "bhk": 2, "rent": 50000},
        }
        response = self.client.post("/verify", json=payload)
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertIn("verdict", body)
        self.assertIn("findings", body)
        self.assertIn("sources", body)
        self.assertIsInstance(body["trace"], list)

    def test_async_verify_job_lifecycle(self):
        payload = {
            "mode": "async",
            "target_type": "text_claim_check",
            "input": {"claim_text": "Indiranagar rents increased in 2026"},
        }
        created = self.client.post("/verify/jobs", json=payload)
        self.assertEqual(created.status_code, 200)
        job_id = created.json()["job_id"]

        fetched = self.client.get(f"/verify/jobs/{job_id}")
        self.assertEqual(fetched.status_code, 200)
        self.assertIn(fetched.json()["status"], {"queued", "running", "completed"})


if __name__ == "__main__":
    unittest.main()
