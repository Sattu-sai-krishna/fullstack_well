import {
  LineChart,
  Line,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";

const COLORS = ["#4f46e5", "#f59e0b", "#10b981", "#ef4444"];

export default function Dashboard({ history, latest, summary }) {
  const trendData = history.map((h) => ({
    id: h.id,
    label: new Date(h.created_at).toLocaleTimeString([], {
      hour: "2-digit",
      minute: "2-digit",
    }),
    risk: h.burnout_risk_score,
  }));

  const importanceData = latest
    ? Object.entries(latest.feature_importance).map(([name, value]) => ({
        name: name.replace(/_/g, " "),
        importance: value,
      }))
    : [];

  const clusterData = summary?.cluster_distribution
    ? Object.entries(summary.cluster_distribution).map(([name, value]) => ({
        name,
        value,
      }))
    : [];

  return (
    <div className="dashboard">
      {latest && (
        <div className="card result-card">
          <h2>Latest result</h2>
          <div className="risk-score">{latest.submission.burnout_risk_score}</div>
          <p className="risk-label">Burnout risk score (0-100)</p>
          <p>
            Profile: <strong>{latest.submission.cluster_label}</strong>
          </p>
          <p className="message">{latest.message}</p>
        </div>
      )}

      <div className="card">
        <h2>Risk trend over submissions</h2>
        <ResponsiveContainer width="100%" height={260}>
          <LineChart data={trendData}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="label" tick={{ fontSize: 11 }} />
            <YAxis domain={[0, 100]} />
            <Tooltip />
            <Line type="monotone" dataKey="risk" stroke="#4f46e5" strokeWidth={2} dot />
          </LineChart>
        </ResponsiveContainer>
      </div>

      <div className="card">
        <h2>What drove the latest prediction</h2>
        <ResponsiveContainer width="100%" height={220}>
          <BarChart data={importanceData} layout="vertical">
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis type="number" />
            <YAxis type="category" dataKey="name" width={120} tick={{ fontSize: 11 }} />
            <Tooltip />
            <Bar dataKey="importance" fill="#10b981" />
          </BarChart>
        </ResponsiveContainer>
      </div>

      <div className="card">
        <h2>Profile distribution (all users)</h2>
        <ResponsiveContainer width="100%" height={220}>
          <PieChart>
            <Pie
              data={clusterData}
              dataKey="value"
              nameKey="name"
              outerRadius={80}
              label
            >
              {clusterData.map((_, i) => (
                <Cell key={i} fill={COLORS[i % COLORS.length]} />
              ))}
            </Pie>
            <Tooltip />
            <Legend />
          </PieChart>
        </ResponsiveContainer>
        {summary && (
          <p className="summary-line">
            {summary.total_submissions} total submissions · avg risk{" "}
            {summary.average_risk_score ?? "—"}
          </p>
        )}
      </div>
    </div>
  );
}
