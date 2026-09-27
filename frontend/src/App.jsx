import { useEffect, useState, useCallback } from "react";
import InputForm from "./components/InputForm.jsx";
import Dashboard from "./components/Dashboard.jsx";
import HistoryTable from "./components/HistoryTable.jsx";
import { analyzeSubmission, getHistory, getSummary, deleteSubmission } from "./api.js";
import "./App.css";

export default function App() {
  const [history, setHistory] = useState([]);
  const [latest, setLatest] = useState(null);
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const refresh = useCallback(async () => {
    try {
      const [h, s] = await Promise.all([getHistory(), getSummary()]);
      setHistory(h);
      setSummary(s);
    } catch (err) {
      setError("Could not reach the API. Is the backend running?");
    }
  }, []);

  useEffect(() => {
    refresh();
  }, [refresh]);

  const handleSubmit = async (payload) => {
    setLoading(true);
    setError(null);
    try {
      const result = await analyzeSubmission(payload);
      setLatest(result);
      await refresh();
    } catch (err) {
      setError("Analysis failed. Check the backend logs.");
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (id) => {
    await deleteSubmission(id);
    await refresh();
  };

  return (
    <div className="app">
      <header>
        <h1>Wellness & Burnout Risk Analyzer</h1>
        <p className="subtitle">
          React → FastAPI → PostgreSQL → scikit-learn → visualization, end to end.
        </p>
      </header>

      {error && <div className="error-banner">{error}</div>}

      <div className="layout">
        <InputForm onSubmit={handleSubmit} loading={loading} />
        <Dashboard history={history} latest={latest} summary={summary} />
      </div>

      <HistoryTable history={history} onDelete={handleDelete} />
    </div>
  );
}
