export default function DistributionChart({ title, data }) {
  const max = Math.max(...data.map(item => item.count), 1);
  return <section className="chart panel"><h2>{title}</h2>{data.length ? <div className="bars">{data.map(item => <div className="bar-row" key={item.label}><span>{item.label}</span><div className="track"><i style={{ width: `${item.count / max * 100}%` }} /></div><b>{item.count}</b></div>)}</div> : <p className="empty">No events yet</p>}</section>;
}
