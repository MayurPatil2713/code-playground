const labels = [['Total vehicles', 'total_vehicles'], ['Cars', 'car'], ['Trucks', 'truck'], ['Buses', 'bus'], ['IN crossings', 'IN'], ['OUT crossings', 'OUT']];
export default function SummaryCards({summary, types, directions}) {
  const values = Object.fromEntries([...(types || []), ...(directions || [])].map(row => [row.label, row.count]));
  return <section className="cards">{labels.map(([label, key]) => <article className="card" key={key}><span>{label}</span><strong>{key === 'total_vehicles' ? summary.total_vehicles : (values[key] || 0)}</strong></article>)}</section>;
}
