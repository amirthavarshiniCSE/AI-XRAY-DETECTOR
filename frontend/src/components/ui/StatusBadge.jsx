import { REVIEW_STATUS } from '../../utils/labels';

export default function StatusBadge({ status }) {
  return <span className={`badge status-${status}`}>{REVIEW_STATUS[status]}</span>;
}
