import { useState, useEffect } from "react";
import { Line } from "react-chartjs-2";
import { Chart as ChartJS, CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend } from "chart.js";
import "./Dashboard.css";
import { DEVICE_ID, fetchJson } from "../api";
ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend);

export default function Dashboard() {
  const [pumpOn, setPumpOn] = useState(null);
  const [weather, setWeather] = useState(null);
  const [error, setError] = useState("");
  const [chart, setChart] = useState({
    labels: [], moisture: [], temp: [], humidity: [],
  });

  useEffect(() => {
    const loadSensors = async () => {
      try {
        const sensor = await fetchJson(`/hardware/latest?device_id=${encodeURIComponent(DEVICE_ID)}`);
        setChart((current) => ({
          labels: [...current.labels, new Date(sensor.timestamp).toLocaleTimeString()].slice(-10),
          moisture: [...current.moisture, sensor.soil_moisture].slice(-10),
          temp: [...current.temp, sensor.temperature].slice(-10),
          humidity: [...current.humidity, sensor.humidity].slice(-10),
        }));
      } catch (requestError) {
        setError(requestError.message);
      }
    };
    loadSensors();
    const id = setInterval(loadSensors, 5000);
    return () => clearInterval(id);
  }, []);

  useEffect(() => {
    fetchJson("/weather/current").then(setWeather).catch((requestError) => setError(requestError.message));
  }, []);

  const handleWater = async () => {
    try {
      const decision = await fetchJson(`/irrigation/decision/${encodeURIComponent(DEVICE_ID)}`);
      setPumpOn(decision.pump_state === "ON");
    } catch (requestError) {
      setError(requestError.message);
    }
  };

  const data = {
    labels: chart.labels,
    datasets: [
      { label: "Moisture", data: chart.moisture, borderColor: "rgb(72, 156, 76)", borderWidth: 4, tension: 0.4, pointRadius: 4, pointHoverRadius: 5 },
      { label: "Temperature", data: chart.temp, borderColor: "#e74c3c", borderWidth: 4, tension: 0.4, pointRadius: 4, pointHoverRadius: 5 },
      { label: "Humidity", data: chart.humidity, borderColor: "#f39c12", borderWidth: 4, tension: 0.4, pointRadius: 4, pointHoverRadius: 5 },
    ],
  };

  const options = { responsive: true, maintainAspectRatio: false, animation: { x: { duration: 1000, easing: `linear` }, y: { duration: 1000, easing: `linear` } }, plugins: { legend: { position: `top` } }, scales: { y: { min: 0, max: 100 }, x: { grid: { display: false } } } };

  return (
    <div className="dash-page dashboard-scroll">
      <div className="top-row-3">
        <div className="card"><div className="c-icon">💧</div><div><div className="c-title">Moisture</div><div className="c-val">{chart.moisture.length ? `${chart.moisture.at(-1).toFixed(1)}%` : "--"}</div></div></div>
        <div className="card"><div className="c-icon">🌡️</div><div><div className="c-title">Temperature</div><div className="c-val">{chart.temp.length ? `${chart.temp.at(-1).toFixed(1)}°C` : "--"}</div></div></div>
        <div className="card"><div className="c-icon">💨</div><div><div className="c-title">Humidity</div><div className="c-val">{chart.humidity.length ? `${chart.humidity.at(-1).toFixed(1)}%` : "--"}</div></div></div>
      </div>

      <div className="middle-row">

        <div className="right-col">
          <div className="card weather-card">
            <div className="c-icon">🌧️</div>
            <div><div className="c-title">Weather</div><div className="c-val">{weather ? `${weather.forecast_temperature.toFixed(1)}°C ${weather.weather_condition}` : "--"}</div><div className="c-small">Rain {weather ? `${weather.rain_probability.toFixed(1)}%` : "--"}</div></div>
          </div>
          <div className="box pump-box">
            <div className="box-head">💧 Pump Control</div>
            <label className="toggle-switch" >
              <input type="checkbox" checked={pumpOn === true} onChange={handleWater} />
              <span className="slider">
                <span className="silder-text">{pumpOn === null ? "--" : pumpOn ? "ON" : "OFF"}</span>
              </span>
            </label>

            <div className="pump-center">
              <div className={`pump-icon-circle ${pumpOn ? 'active zoom' : ""}`} style={{ background: pumpOn ? `#dcfce` : `#e0f2fe`, color: pumpOn ? `#15803d` : `black` }}>🚰</div>
              <div className="pump-text">{pumpOn === null ? "Pump status unavailable" : pumpOn ? "Pump is Running" : "Pump is Stopped"}</div>
            </div>
            <button className={`btn-water ${pumpOn ? 'red' : 'green'}`} onClick={handleWater}>{pumpOn ? '🔴 Refresh Pump Decision' : '💧 Request Watering Decision'}</button>
          </div>
        </div>

        <div className="box chart-box">
          <div className="box-head">📈 Chart</div>
          <div className="chart-wrap"><Line options={options} data={data} /></div>
        </div>
      </div>
      {error && <div className="box error-box">{error}</div>}
    </div>
  );
}