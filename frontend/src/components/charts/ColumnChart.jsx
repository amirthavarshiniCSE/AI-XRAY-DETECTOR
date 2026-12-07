export default function ColumnChart({ items }) {
  const max = Math.max(1, ...items.map((i) => i.count));
  return (
    <ul className="columns">
      {items.map((item) => (
        <li key={item.label}>
          <strong>{item.count}</strong>
          <span className="column" style={{ height: `${(item.count / max) * 8}rem` }} />
          <span>{item.label}</span>
        </li>
      ))}
    </ul>
  );
}
