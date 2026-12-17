import unittest,sqlite3
from pathlib import Path
from workflow import route,ingest,snapshot
ROOT=Path(__file__).parents[1]
class WorkflowTests(unittest.TestCase):
    def test_route_boundaries(self):
        self.assertEqual(route("equipment",49999),"READY_FOR_REVIEW")
        self.assertEqual(route("equipment",50000),"REVIEW")
        self.assertEqual(route("travel",1),"REVIEW")
    def test_idempotency(self):
        with sqlite3.connect(":memory:") as db:
            self.assertEqual(ingest(db,ROOT/"data/requests.csv"),{"inserted":5,"duplicates":1,"rejected":0})
            self.assertEqual(ingest(db,ROOT/"data/requests.csv")["inserted"],0)
            self.assertEqual(len(snapshot(db)["audit"]),5)
    def test_invalid(self):
        with self.assertRaises(ValueError):route("unknown",100)
        with self.assertRaises(ValueError):route("equipment",0)
