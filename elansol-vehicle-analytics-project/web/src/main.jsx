import React, {useEffect, useState} from 'react';
import {createRoot} from 'react-dom/client';
import './styles.css';

const API = import.meta.env.VITE_API_URL || 'http://localhost:8000';
const get = path => fetch(`${API}${path}`).then(r => r.json());

function App() {
  const [summary, setSummary] = useState({total: 0, by_color: {}});
  const [events, setEvents] = useState([]);
  const [error, setError] = useState('');
  useEffect(() => {
    const refresh = () => Promise.all([get('/api/summary'), get('/api/events')])
      .then(([s, e]) => { setSummary(s); setEvents(e); setError(''); })
      .catch(() => setError('Waiting for the analytics API…'));
    refresh(); const id = setInterval(refresh, 3000); return () => clearInterval(id);
  }, []);
  return <main>
    <header><span className="eyebrow">REAL-TIME COMPUTER VISION</span><h1>Vehicle Analytics</h1><p>Traffic camera · line-crossing events · auto-refreshes every 3 seconds</p></header>
    {error && <div className="notice">{error}</div>}
    <section className="metrics"><article><span>Total crossings</span><strong>{summary.total}</strong></article>
      {Object.entries(summary.by_color || {}).map(([color, count]) => <article key={color}><span>{color}</span><strong>{count}</strong></article>)}</section>
    <section className="panel"><h2>Latest counted vehicles</h2><table><thead><tr><th>Time</th><th>Track ID</th><th>Color</th><th>Direction</th><th>Confidence</th></tr></thead>
      <tbody>{events.map(e => <tr key={e.id}><td>{new Date(e.crossed_at).toLocaleString()}</td><td>#{e.vehicle_id}</td><td><span className="tag">{e.color}</span></td><td>{e.direction}</td><td>{(e.confidence * 100).toFixed(0)}%</td></tr>)}</tbody></table>
      {!events.length && <p className="empty">No crossings yet. Start the stream and DeepStream pipeline.</p></section>
  </main>
}
createRoot(document.getElementById('root')).render(<App/>);
