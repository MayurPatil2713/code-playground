export default function CameraStatus({connected, summary}) {
  return <section className="camera-status panel"><h2>Data source</h2><p><span className={`dot ${connected ? 'online' : 'offline'}`} /> {connected ? 'FastAPI and PostgreSQL reachable' : 'Waiting for backend'}</p><small>{summary.demo_events > 0 ? `${summary.demo_events} event(s) marked DEMO — not live AI inference.` : 'No demo events in the current dataset.'}</small></section>;
}
