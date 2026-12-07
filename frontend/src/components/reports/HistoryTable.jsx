import { Link } from 'react-router-dom';
import { formatDateTime } from '../../utils/format';
import StatusBadge from '../ui/StatusBadge';

export default function HistoryTable({ items }) {
  if (!items.length) return <p>No analyses found.</p>;
  return (
    <div className="table-wrap">
      <table>
        <thead><tr><th>Exam date</th><th>Patient</th><th>Findings</th><th>Review</th><th>Analysed</th><th>Actions</th></tr></thead>
        <tbody>
          {items.map((item) => (
            <tr key={item.report_id}>
              <td>{item.examination_date}</td>
              <td>{item.patient_name} <span className="muted">({item.patient_id})</span></td>
              <td>{item.findings.length ? item.findings.join(', ') : 'None above threshold'}</td>
              <td><StatusBadge status={item.review_status} /></td>
              <td>{formatDateTime(item.created_at)}</td>
              <td className="actions">
                <Link to={`/reports/${item.report_id}`}>Open</Link>
                <Link to={`/reports/${item.report_id}/download`}>Report</Link>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
