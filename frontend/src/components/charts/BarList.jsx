/** Horizontal bars: `items` is [{ label, count }]. */
export default function BarList({ items, empty = 'No data yet.' }) {
  const max = Math.max(0, ...items.map((i) => i.count));
  if (!max) return <p className="muted">{empty}</p>;
  return (
    <ul className="barlist">
      {items.map((item) => (
        <li key={item.label}>
          <span>{item.label}</span>
          <span className="bar-track"><span className="bar" style={{ width: `${(item.count / max) * 100}%` }} /></span>
          <strong>{item.count}</strong>
        </li>
      ))}
    </ul>
  );
}
