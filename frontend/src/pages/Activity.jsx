import { useState } from 'react';
import { accountApi } from '../api';
import ErrorAlert from '../components/ui/ErrorAlert';
import Pagination from '../components/ui/Pagination';
import Spinner from '../components/ui/Spinner';
import { useLoad } from '../hooks/useLoad';
import { formatDateTime } from '../utils/format';
import { ACTIONS } from '../utils/labels';

export default function Activity() {
  const [page, setPage] = useState(1);
  const { data, error, loading } = useLoad(() => accountApi.activity(page), [page]);
  return (
    <>
      <h1>Account activity</h1>
      <ErrorAlert error={error} />
      {loading ? <Spinner /> : data && (
        <div className="table-wrap">
          <table>
            <thead><tr><th>When</th><th>Action</th><th>Reference</th></tr></thead>
            <tbody>
              {data.items.map((e, i) => (
                <tr key={i}>
                  <td>{formatDateTime(e.created_at)}</td><td>{ACTIONS[e.action] || e.action}</td><td>{e.target || '—'}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      <Pagination data={data} onChange={setPage} />
    </>
  );
}
