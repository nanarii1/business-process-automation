"""Idempotent workflow simulation: validate, classify, queue and audit."""
import argparse,csv,json,sqlite3
from pathlib import Path
ROOT=Path(__file__).parent
SCHEMA="""
CREATE TABLE IF NOT EXISTS requests (id TEXT PRIMARY KEY, category TEXT NOT NULL, cents INTEGER NOT NULL, status TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS audit (id INTEGER PRIMARY KEY, request_id TEXT, event TEXT NOT NULL, details TEXT);
"""
def route(category,cents):
    if category not in {"equipment","training","travel"} or not 0<cents<=10**9:
        raise ValueError("Invalid fictional request")
    return "REVIEW" if cents>=50000 or category=="travel" else "READY_FOR_REVIEW"
def ingest(db,path):
    db.executescript(SCHEMA);counts={"inserted":0,"duplicates":0,"rejected":0}
    with open(path,encoding="utf-8",newline="") as file, db:
        for n,row in enumerate(csv.DictReader(file),2):
            try:
                rid=row["request_id"].strip();category=row["category"].strip();cents=int(row["amount_cents"])
                if not rid:raise ValueError("Missing request ID")
                status=route(category,cents)
                current=db.execute("SELECT category,cents FROM requests WHERE id=?",(rid,)).fetchone()
                if current:
                    if tuple(current)!=(category,cents):raise ValueError("Conflicting duplicate")
                    counts["duplicates"]+=1;continue
                db.execute("INSERT INTO requests VALUES (?,?,?,?)",(rid,category,cents,status))
                db.execute("INSERT INTO audit(request_id,event,details) VALUES (?,?,?)",(rid,"QUEUED",status))
                counts["inserted"]+=1
            except (ValueError,TypeError,AttributeError):
                db.execute("INSERT INTO audit(request_id,event,details) VALUES (?,?,?)",(None,"REJECTED",f"Row {n}: invalid or conflicting data"))
                counts["rejected"]+=1
    return counts
def snapshot(db):
    return {"queue":[dict(zip(("request_id","category","amount_cents","status"),r)) for r in db.execute("SELECT * FROM requests ORDER BY id")],
            "audit":[dict(zip(("request_id","event","details"),r)) for r in db.execute("SELECT request_id,event,details FROM audit ORDER BY id")]}
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--source",default=str(ROOT/"data/requests.csv"));p.add_argument("--db",default="workflow.db");p.add_argument("--output",default="report.json");a=p.parse_args()
    with sqlite3.connect(a.db) as db:
        stats=ingest(db,a.source);result={"ingest":stats,**snapshot(db)}
    Path(a.output).write_text(json.dumps(result,indent=2)+"\n")
    print(stats)
