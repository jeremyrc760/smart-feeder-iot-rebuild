import React, { useCallback, useEffect, useMemo, useState } from "react";
import { createRoot } from "react-dom/client";
import {
  Activity,
  AlertTriangle,
  Droplets,
  Gauge,
  RefreshCw,
  Thermometer,
  Waves,
  Wifi,
} from "lucide-react";
import "./styles.css";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:7071/api";
const DEVICE_ID = import.meta.env.VITE_DEVICE_ID || "pi-feeder-sim-01";
const REFRESH_MS = 3000;

function formatTime(value) {
  if (!value) return "No reading";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  return new Intl.DateTimeFormat("en", {
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
  }).format(date);
}

function ageInSeconds(value) {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return null;
  return Math.max(0, Math.round((Date.now() - date.getTime()) / 1000));
}

function getWaterTone(level) {
  if (level == null) return "neutral";
  if (level < 60) return "danger";
  if (level < 70) return "warning";
  return "healthy";
}

function MetricCard({ icon: Icon, label, value, unit, tone, footer }) {
  return (
    <section className={`metric metric-${tone || "neutral"}`}>
      <div className="metric-header">
        <span className="metric-icon">
          <Icon size={22} strokeWidth={2.2} />
        </span>
        <span className="metric-label">{label}</span>
      </div>
      <div className="metric-value-row">
        <span className="metric-value">{value ?? "--"}</span>
        <span className="metric-unit">{unit}</span>
      </div>
      <div className="meter" aria-hidden="true">
        <span style={{ width: `${Math.max(5, Math.min(Number(value) || 0, 100))}%` }} />
      </div>
      <p>{footer}</p>
    </section>
  );
}

function EventList({ events }) {
  if (!events.length) {
    return (
      <div className="empty-events">
        <Activity size={22} />
        <span>No recent device events</span>
      </div>
    );
  }

  return (
    <ol className="events-list">
      {events.map((event, index) => (
        <li key={`${event.timestamp}-${event.name}-${index}`}>
          <span className={`event-mark event-${event.severity || event.status || "info"}`} />
          <div>
            <strong>{event.name || event.kind}</strong>
            <p>{event.message || event.status || "Device event recorded"}</p>
          </div>
          <time>{formatTime(event.timestamp)}</time>
        </li>
      ))}
    </ol>
  );
}

function App() {
  const [state, setState] = useState(null);
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const fetchDashboard = useCallback(async () => {
    try {
      const [stateResponse, eventsResponse] = await Promise.all([
        fetch(`${API_BASE_URL}/device-state?device_id=${encodeURIComponent(DEVICE_ID)}`),
        fetch(`${API_BASE_URL}/events?device_id=${encodeURIComponent(DEVICE_ID)}&limit=8`),
      ]);

      if (!stateResponse.ok) {
        throw new Error(`Device state request failed: ${stateResponse.status}`);
      }
      if (!eventsResponse.ok) {
        throw new Error(`Events request failed: ${eventsResponse.status}`);
      }

      setState(await stateResponse.json());
      setEvents(await eventsResponse.json());
      setError("");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Dashboard request failed");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchDashboard();
    const timer = window.setInterval(fetchDashboard, REFRESH_MS);
    return () => window.clearInterval(timer);
  }, [fetchDashboard]);

  const freshness = useMemo(() => ageInSeconds(state?.timestamp), [state]);
  const waterTone = getWaterTone(state?.water_level_pct);
  const online = freshness != null && freshness < 15;

  return (
    <main className="dashboard-shell">
      <header className="topbar">
        <div>
          <span className="eyebrow">Azure IoT Hub</span>
          <h1>Smart Feeder Dashboard</h1>
        </div>
        <div className={`connection-pill ${online ? "online" : "offline"}`}>
          <Wifi size={18} />
          <span>{online ? "Live" : "Waiting"}</span>
        </div>
      </header>

      <section className="status-band">
        <div>
          <span>Device</span>
          <strong>{state?.device_id || DEVICE_ID}</strong>
        </div>
        <div>
          <span>Last reading</span>
          <strong>{formatTime(state?.timestamp)}</strong>
        </div>
        <div>
          <span>Refresh</span>
          <strong>{loading ? "Loading" : `${REFRESH_MS / 1000}s`}</strong>
        </div>
        <button type="button" onClick={fetchDashboard} aria-label="Refresh dashboard">
          <RefreshCw size={18} />
        </button>
      </section>

      {error && (
        <section className="error-band">
          <AlertTriangle size={18} />
          <span>{error}</span>
        </section>
      )}

      <section className="content-grid">
        <div className="metrics-grid">
          <MetricCard
            icon={Thermometer}
            label="Temperature"
            value={state?.temperature_c}
            unit="C"
            tone="warm"
            footer="Ambient feeder area"
          />
          <MetricCard
            icon={Droplets}
            label="Humidity"
            value={state?.humidity_pct}
            unit="%"
            tone="cool"
            footer="Relative humidity"
          />
          <MetricCard
            icon={Waves}
            label="Water Level"
            value={state?.water_level_pct}
            unit="%"
            tone={waterTone}
            footer={waterTone === "danger" ? "Low water alert" : "Reservoir level"}
          />
        </div>

        <section className="events-panel">
          <div className="panel-heading">
            <div>
              <span className="eyebrow">Device events</span>
              <h2>Recent Activity</h2>
            </div>
            <Gauge size={22} />
          </div>
          <EventList events={events} />
        </section>
      </section>
    </main>
  );
}

createRoot(document.getElementById("root")).render(<App />);
