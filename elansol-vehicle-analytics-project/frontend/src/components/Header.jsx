export default function Header({connected, refreshedAt}) {
  return <header className="header"><div><p className="eyebrow">REAL-TIME TRAFFIC INTELLIGENCE</p><h1>Vehicle Analytics</h1></div><div className="header-meta"><span className={`status ${connected ? 'online' : 'offline'}`}>{connected ? 'API connected' : 'API unavailable'}</span><small>Refreshed {refreshedAt ? refreshedAt.toLocaleTimeString() : '—'}</small></div></header>;
}
