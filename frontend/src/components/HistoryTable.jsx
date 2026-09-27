export default function HistoryTable({ history, onDelete }) {
  if (!history.length) return null;

  return (
    <div className="card">
      <h2>Submission history</h2>
      <div className="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Time</th>
              <th>User</th>
              <th>Risk</th>
              <th>Profile</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {[...history].reverse().map((h) => (
              <tr key={h.id}>
                <td>{new Date(h.created_at).toLocaleString()}</td>
                <td>{h.user_name}</td>
                <td>{h.burnout_risk_score}</td>
                <td>{h.cluster_label}</td>
                <td>
                  <button className="link-btn" onClick={() => onDelete(h.id)}>
                    delete
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
