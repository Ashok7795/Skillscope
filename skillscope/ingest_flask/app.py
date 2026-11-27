"""Flask micro-service: the *ingestion* edge. Accepts CSV uploads or single jobs,
validates them and loads them through the shared ETL."""
import csv
import io

from flask import Flask, jsonify, request

from etl.load import load_rows
from etl.skills import extract_skills

app = Flask(__name__)


@app.get("/health")
def health():
    return {"status": "ok", "service": "ingest"}


@app.post("/ingest/job")
def ingest_job():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify(error="JSON object body required"), 400
    try:
        inserted, skipped = load_rows([payload])
    except (ValueError, KeyError) as e:
        return jsonify(error=str(e)), 422
    return jsonify(inserted=inserted, skipped=skipped,
                   skills_detected=extract_skills(payload["description"])), 201


@app.post("/ingest/csv")
def ingest_csv():
    f = request.files.get("file")
    if f is None or not f.filename.lower().endswith(".csv"):
        return jsonify(error="upload a .csv file in form field 'file'"), 400
    rows = list(csv.DictReader(io.StringIO(f.read().decode("utf-8-sig"))))
    try:
        inserted, skipped = load_rows(rows)
    except (ValueError, KeyError) as e:
        return jsonify(error=str(e)), 422
    return jsonify(rows=len(rows), inserted=inserted, skipped=skipped), 201


if __name__ == "__main__":
    app.run(port=5000, debug=True)
