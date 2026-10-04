import { useState, useEffect } from "react";
import { Line } from "react-chartjs-2";
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
} from "chart.js";
import "./Dashboard.css";
import { DEVICE_ID, fetchJson } from "./src/api";

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
);

const backgroundZonesPlugin = {
  id: "backgroundZones",
  beforeDraw(chart) {
    const {
      ctx,
      chartArea: { left, right },
      scales: { y },
    } = chart;

    if (!y) return;

    ctx.save();
    const y0 = y.getPixelForValue(0);
    const y30 = y.getPixelForValue(30);
    const y60 = y.getPixelForValue(60);
    const y100 = y.getPixelForValue(100);

    ctx.fillStyle = "rgba(239, 68, 68, 0.22)";
    ctx.fillRect(left, y30, right - left, y0 - y30);

    ctx.fillStyle = "rgba(234, 179, 8, 0.22)";
    ctx.fillRect(left, y60, right - left, y30 - y60);

    ctx.fillStyle = "rgba(34, 197, 94, 0.25)";
    ctx.fillRect(left, y100, right - left, y60 - y100);

    ctx.restore();
  },
};

const pulsingPointPlugin = {
  id: "pulsingPoint",
  afterDraw(chart) {
    const meta = chart.getDatasetMeta(0);
    if (!meta || !meta.data.length) return;

    const lastPoint = meta.data[meta.data.length - 1];
    const { x, y } = lastPoint;
    const { ctx } = chart;

    const time = Date.now() / 250;
    const radius = 6 + Math.sin(time) * 4;
    const opacity = 0.6 + Math.sin(time) * 0.35;

    ctx.save();
    ctx.beginPath();
    ctx.arc(x, y, radius + 4, 0, 2 * Math.PI);
    ctx.fillStyle = `rgba(34, 211, 238, ${opacity})`;
    ctx.shadowColor = "#22d3ee";
    ctx.shadowBlur = 10;
    ctx.fill();

    ctx.beginPath();
    ctx.arc(x, y, 5, 0, 2 * Math.PI);
    ctx.fillStyle = "#ffffff";
    ctx.fill();
    ctx.lineWidth = 2;
    ctx.strokeStyle = "#0284c7";
    ctx.stroke();
    ctx.restore();
  },
};

export default function Dashboard() {
  const [pumpOn, setPumpOn] = useState(null);
  const [controlMode, setControlMode] = useState("automatic");
  const [weather, setWeather] = useState(null);
  const [error, setError] = useState("");
  const [aiDecision, setAiDecision] = useState({
    moisture: 28,
    mlPrediction: "Water Required",
    rainProb: 80,
    decision: "DELAY",
  });

  const [chart, setChart] = useState({
    labels: ["10:00", "10:05", "10:10", "10:15", "10:20", "10:25"],
    moisture: [22, 25, 28, 27, 26, 28],
    temp: [28, 29, 29.5, 30, 30.2, 31],
    humidity: [65, 62, 60, 58, 55, 54],
  });

  useEffect(() => {
    const loadSensors = async () => {
      try {
        const sensor = await fetchJson(
          `/hardware/latest?device_id=${encodeURIComponent(DEVICE_ID)}`,
          { headers: { "Access-Control-Allow-Origin": "*" } }
        );
        if (sensor) {
          setChart((current) => ({
            labels: [
              ...current.labels,
              new Date(sensor.timestamp || Date.now()).toLocaleTimeString([], {
                hour: "2-digit",
                minute: "2-digit",
              }),
            ].slice(-10),
            moisture: [...current.moisture, sensor.soil_moisture].slice(-10),
            temp: [...current.temp, sensor.temperature].slice(-10),
            humidity: [...current.humidity, sensor.humidity].slice(-10),
          }));
        }
      } catch (requestError) {
        // Soft fallback
      }
    };

    loadSensors();
    const id = setInterval(loadSensors, 5000);
    return () => clearInterval(id);
  }, []);

  useEffect(() => {
    fetchJson("/weather/current", {
      headers: { "Access-Control-Allow-Origin": "*" },
    })
      .then((data) => {
        setWeather(data);
        if (data && data.rain_probability !== undefined) {
          setAiDecision((prev) => ({
            ...prev,
            rainProb: data.rain_probability,
          }));
        }
      })
      .catch(() => { });
  }, []);

  const handleAutomaticWater = async () => {
    try {
      const decision = await fetchJson(
        `/irrigation/decision/${encodeURIComponent(DEVICE_ID)}`,
        { headers: { "Access-Control-Allow-Origin": "*" } }
      );
      if (decision) {
        setPumpOn(decision.pump_state === "ON");
        setAiDecision({
          moisture: decision.soil_moisture ?? 28,
          mlPrediction: decision.ml_prediction || "Water Required",
          rainProb: decision.rain_probability ?? 80,
          decision: decision.final_decision || "DELAY",
        });
      }
      setError("");
    } catch (requestError) {
      setError(requestError.message);
    }
  };

  const handleManualWater = async (event) => {
    const state = event.target.checked ? "ON" : "OFF";
    try {
      await fetchJson("/hardware/pump", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "Access-Control-Allow-Origin": "*",
        },
        body: JSON.stringify({
          device_id: DEVICE_ID,
          state,
          duration_seconds: state === "ON" ? 120 : 0,
        }),
      });
      setPumpOn(state === "ON");
      setError("");
    } catch (requestError) {
      setError(requestError.message);
    }
  };

  const chart1Data = {
    labels: chart.labels,
    datasets: [
      {
        label: "Moisture (%)",
        data: chart.moisture,
        borderColor: "#22c55e",
        backgroundColor: "rgba(34, 197, 94, 0.25)",
        borderWidth: 3,
        tension: 0.35,
        pointRadius: 4,
      },
      {
        label: "Temperature (°C)",
        data: chart.temp,
        borderColor: "#f43f5e",
        borderWidth: 2,
        borderDash: [4, 4],
        tension: 0.35,
        pointRadius: 3,
      },
    ],
  };

  const chart1Options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: "top",
        labels: {
          color: "#ffffff",
          boxWidth: 12,
          font: { family: "'Outfit', sans-serif", size: 11, weight: "700" },
        },
      },
    },
    scales: {
      y: {
        min: 0,
        max: 100,
        ticks: { color: "#f1f5f9", stepSize: 20, font: { size: 10 } },
        grid: { color: "rgba(255, 255, 255, 0.15)" },
      },
      x: {
        ticks: { color: "#f1f5f9", font: { size: 10 } },
        grid: { display: false },
      },
    },
  };

  const chart2Data = {
    labels: chart.labels,
    datasets: [
      {
        label: "Soil Moisture (%)",
        data: chart.moisture,
        borderColor: "#38bdf8",
        backgroundColor: "rgba(56, 189, 248, 0.25)",
        fill: true,
        borderWidth: 3,
        tension: 0.4,
        pointRadius: 3,
      },
      {
        label: "Humidity (%)",
        data: chart.humidity,
        borderColor: "#facc15",
        borderWidth: 2,
        tension: 0.4,
        pointRadius: 3,
      },
    ],
  };

  const chart2Options = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: {
        position: "top",
        labels: {
          color: "#ffffff",
          boxWidth: 12,
          font: { family: "'Outfit', sans-serif", size: 11, weight: "700" },
        },
      },
    },
    scales: {
      y: {
        min: 0,
        max: 100,
        ticks: { color: "#f1f5f9", stepSize: 20, font: { size: 10 } },
        grid: { color: "rgba(255, 255, 255, 0.15)" },
      },
      x: {
        ticks: { color: "#f1f5f9", font: { size: 10 } },
        grid: { display: false },
      },
    },
  };

  const currentMoisture = chart.moisture.length
    ? chart.moisture.at(-1)
    : aiDecision.moisture;

  return (
    <div className="dash-page">
      <div className="top-row-3">
        <div className="card glow-card-green">
          <div className="c-icon glow-icon-green">💧</div>
          <div>
            <div className="c-title">Moisture</div>
            <div className="c-val glow-text">
              {chart.moisture.length
                ? `${chart.moisture.at(-1).toFixed(1)}%`
                : "--"}
            </div>
          </div>
        </div>

        <div className="card glow-card-orange">
          <div className="c-icon glow-icon-orange">🌡️</div>
          <div>
            <div className="c-title">Temperature</div>
            <div className="c-val glow-text">
              {chart.temp.length ? `${chart.temp.at(-1).toFixed(1)}°C` : "--"}
            </div>
          </div>
        </div>

        <div className="card glow-card-blue">
          <div className="c-icon glow-icon-blue">💨</div>
          <div>
            <div className="c-title">Humidity</div>
            <div className="c-val glow-text">
              {chart.humidity.length
                ? `${chart.humidity.at(-1).toFixed(1)}%`
                : "--"}
            </div>
          </div>
        </div>
      </div>

      <div className="middle-row">
        <div className="left-col">
          <div className="card weather-card glow-card-weather">
            <div className="c-icon glow-icon-weather">🌧️</div>
            <div>
              <div className="c-title">Weather</div>
              <div className="c-val glow-text-sm">
                {weather
                  ? `${weather.forecast_temperature.toFixed(1)}°C ${weather.weather_condition
                  }`
                  : "29.0°C Rainy"}
              </div>
              <div className="c-small">
                Rain{" "}
                {weather
                  ? `${weather.rain_probability.toFixed(1)}%`
                  : `${aiDecision.rainProb}%`}
              </div>
            </div>
          </div>

          <div className="box ai-card glow-box">
            <div className="box-head">🧠 AI Decision Engine</div>
            <div className="ai-grid">
              <div className="ai-item">
                <span className="ai-label">Soil Moisture</span>
                <span className="ai-val highlight">{currentMoisture}%</span>
              </div>
              <div className="ai-item">
                <span className="ai-label">ML Prediction</span>
                <span className="ai-val warn">{aiDecision.mlPrediction}</span>
              </div>
              <div className="ai-item">
                <span className="ai-label">Rain Probability</span>
                <span className="ai-val info">{aiDecision.rainProb}%</span>
              </div>
              <div className="ai-item final">
                <span className="ai-label">Final Decision</span>
                <span
                  className={`ai-badge ${aiDecision.decision.toLowerCase()}`}
                >
                  {aiDecision.decision}
                </span>
              </div>
            </div>
          </div>

          <div className="box pump-box glow-box">
            <div className="box-head">💧 Pump Control</div>
            <div className="control-mode">
              <button
                className={controlMode === "automatic" ? "mode-active" : ""}
                onClick={() => {
                  setControlMode("automatic");
                  handleAutomaticWater();
                }}
              >
                Automatic Mode
              </button>
              <button
                className={controlMode === "manual" ? "mode-active" : ""}
                onClick={() => setControlMode("manual")}
              >
                Manual
              </button>
            </div>
            {controlMode === "manual" && (
              <label className="toggle-switch">
                <input
                  type="checkbox"
                  checked={pumpOn === true}
                  onChange={handleManualWater}
                />
                <span className="slider"></span>
              </label>
            )}
            <div className="pump-center">
              <div
                className={`pump-icon-circle ${pumpOn ? "active zoom" : ""}`}
              >
                🚰
              </div>
              <div className="pump-text">
                {pumpOn === null
                  ? "SYSTEM READY"
                  : pumpOn
                    ? "PUMP ACTIVE"
                    : "PUMP STOPPED"}
              </div>
            </div>
            {controlMode === "automatic" && (
              <button
                className="btn-water glow-btn-green"
                onClick={handleAutomaticWater}
              >
                Execute Auto Decision
              </button>
            )}
            {controlMode === "manual" && (
              <div className="manual-note">Manual override engaged.</div>
            )}
          </div>
        </div>

        <div className="right-col charts-container">
          <div className="box chart-box glow-box">
            <div className="box-head chart-header">
              <span>📈 Live Moisture Zones</span>
              <div className="zone-legend">
                <span className="z-tag red">Dry</span>
                <span className="z-tag yellow">Moderate</span>
                <span className="z-tag green">Healthy</span>
              </div>
            </div>
            <div className="chart-wrap">
              <Line
                options={chart1Options}
                data={chart1Data}
                plugins={[backgroundZonesPlugin, pulsingPointPlugin]}
              />
            </div>
          </div>

          <div className="box chart-box glow-box">
            <div className="box-head">📊 Analytics Trend</div>
            <div className="chart-wrap">
              <Line options={chart2Options} data={chart2Data} />
            </div>
          </div>
        </div>
      </div>

      {error && <div className="box error-box">{error}</div>}
    </div>
  );
}