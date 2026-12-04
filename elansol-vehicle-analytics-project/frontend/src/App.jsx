import {useCallback, useEffect, useState} from 'react';
import {api} from './services/api';
import Sidebar from './components/Sidebar';
import Header from './components/Header';
import SummaryCards from './components/SummaryCards';
import DistributionChart from './components/DistributionChart';
import RecentEventsTable from './components/RecentEventsTable';
import CameraStatus from './components/CameraStatus';

const empty = {total_vehicles: 0, demo_events: 0, deepstream_events: 0};
export default function App() {
  const [data, setData] = useState({summary: empty, colors: [], types: [], directions: [], events: []});
  const [error, setError] = useState(''); const [loading, setLoading] = useState(true); const [refreshedAt, setRefreshedAt] = useState(null);
  const refresh = useCallback(async () => { try { const [health, summary, colors, types, directions, events] = await Promise.all([api.health(), api.summary(), api.colors(), api.types(), api.directions(), api.events()]); setData({summary, colors, types, directions, events}); setError(health.database === 'connected' ? '' : 'Database is unavailable'); setRefreshedAt(new Date()); } catch { setError('Cannot reach the backend. Start FastAPI and PostgreSQL, then retry.'); } finally { setLoading(false); } }, []);
  useEffect(() => { refresh(); const id = setInterval(refresh, 5000); return () => clearInterval(id); }, [refresh]);
  return <div className="shell"><Sidebar/><main><Header connected={!error} refreshedAt={refreshedAt}/>{error && <div className="notice">{error}</div>}{loading ? <p className="loading">Loading analytics…</p> : <><SummaryCards summary={data.summary} types={data.types} directions={data.directions}/><div className="chart-grid"><DistributionChart title="Vehicle types" data={data.types}/><DistributionChart title="Vehicle colours" data={data.colors}/><DistributionChart title="Directions" data={data.directions}/><CameraStatus connected={!error} summary={data.summary}/></div><RecentEventsTable events={data.events}/></>}</main></div>;
}
