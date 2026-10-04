import { useEffect, useState } from "react";
import "./History.css";
import { fetchJson } from "./src/api";

export default function History() {
  const [logs, setLogs] = useState([]);
  const [error, setError] = useState("");

  useEffect(() => {
    fetchJson("/irrigation/history")
      .then(setLogs)
      .catch((requestError) => setError(requestError.message));
  }, []);

  return (
    <div className="history-page">
      <h1 className="history-title">💧 Decision History</h1>
      <div className="history-card">
        <h2 className="history-subtitle">📊 Recent Activity</h2>
        <div className="table-wrapper">
          <table className="history-table">
            <thead>
              <tr>
                <th>Date</th>
                <th>Time</th>
                <th>ML Prediction</th>
                <th>Confidence</th>
                <th>Rain %</th>
                <th>Rainfall (mm)</th>
                <th>Final Decision</th>
                <th>Pump State</th>
                <th>Reason</th>
              </tr>
            </thead>
            <tbody>
              {error ? (
                <tr>
                  <td colSpan="9" className="status-cell error-cell">
                    ⚠️ {error}
                  </td>
                </tr>
              ) : logs.length === 0 ? (
                <tr>
                  <td colSpan="9" className="status-cell">
                    No history records available.
                  </td>
                </tr>
              ) : (
                logs.map((log) => (
                  <tr key={log.id}>
                    <td>{new Date(log.created_at).toLocaleDateString()}</td>
                    <td>{new Date(log.created_at).toLocaleTimeString()}</td>
                    <td>{log.ml_prediction ? "YES" : "NO"}</td>
                    <td>
                      {log.confidence == null
                        ? "--"
                        : `${(log.confidence * 100).toFixed(0)}%`}
                    </td>
                    <td>
                      {log.rain_probability != null
                        ? `${log.rain_probability.toFixed(1)}%`
                        : "--"}
                    </td>
                    <td>
                      {log.expected_rainfall_mm != null
                        ? `${log.expected_rainfall_mm.toFixed(1)} mm`
                        : "--"}
                    </td>
                    <td>{log.final_decision}</td>
                    <td>{log.pump_state}</td>
                    <td>{log.reason}</td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}