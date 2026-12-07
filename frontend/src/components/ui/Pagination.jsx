export default function Pagination({ data, onChange }) {
  if (!data || data.total <= data.page_size) return null;
  const pages = Math.ceil(data.total / data.page_size);
  return (
    <nav className="actions pagination" aria-label="Pages">
      <button className="button secondary" disabled={data.page <= 1} onClick={() => onChange(data.page - 1)}>Previous</button>
      <span>Page {data.page} of {pages}</span>
      <button className="button secondary" disabled={data.page >= pages} onClick={() => onChange(data.page + 1)}>Next</button>
    </nav>
  );
}
