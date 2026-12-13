# Routine Lab

Compare two fictional routines using a random forest and K-means trained on synthetic examples. This is an educational demo. Scores have no clinical interpretation.

Run Python 3.11 in backend with `pip install -r requirements.txt` then `uvicorn app.main:app --reload`. In frontend use `npm ci` and `npm run dev`. Open http://localhost:5173.

POST /api/compare runs without storage. The UI keeps ten comparisons in memory until refresh and supports CSV export. Optional server history requires DATABASE_URL and a private X-Session header of 64 lowercase hexadecimal characters. Check /health for storage availability.
