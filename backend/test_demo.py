import os
import tempfile
import unittest
from fastapi.testclient import TestClient
from unittest.mock import patch
from app.main import app
from app import database

sample = dict(hours_worked=8, sleep_hours=7, stress_level=5, exercise_freq=3, tasks_completed=12)


class Demo(unittest.TestCase):
    def test_compare_without_database(self):
        with patch.dict(os.environ, DATABASE_URL="postgresql://localhost:1/missing"):
            c = TestClient(app)
            self.assertEqual(c.get("/health").json()["history"], "unavailable")
            body = dict(baseline=sample, scenario=sample)
            self.assertEqual(c.post("/api/compare", json=body).json()["delta"], 0)
            body["scenario"] = dict(sample, hours_worked=22)
            self.assertEqual(c.post("/api/compare", json=body).status_code, 422)
            self.assertEqual(c.get("/api/history", headers={"x-session":"a"*64}).status_code, 503)

    def test_isolation(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(os.environ, DATABASE_URL="sqlite:///"+tmp+"/test.db"):
            database._retry = 0
            c = TestClient(app)
            a, b = ({"x-session":ch*64} for ch in "ab")
            row = c.post("/api/analyze", json=sample, headers=a).json()["submission"]
            self.assertEqual(c.get("/api/history").status_code, 422)
            self.assertEqual(len(c.get("/api/history", headers=a).json()), 1)
            self.assertEqual(c.get("/api/history", headers=b).json(), [])
            self.assertEqual(c.get("/api/summary", headers=b).json()["total_submissions"], 0)
            path = "/api/submissions/"+str(row["id"])
            self.assertEqual(c.delete(path, headers=b).status_code, 404)
            self.assertEqual(c.delete(path, headers=a).status_code, 200)
            database._engine.dispose()
            database._engine = None
