import { useState } from 'react';
import { reportsApi } from '../../api';
import { useToast } from '../../context/Toast';
import { formatDateTime } from '../../utils/format';
import { REVIEW_STATUS, VERDICTS } from '../../utils/labels';
import ErrorAlert from '../ui/ErrorAlert';
import SelectField from '../ui/SelectField';

const STATUSES = Object.entries(REVIEW_STATUS).filter(([key]) => key !== 'pending');

export default function ReviewPanel({ report, onSaved }) {
  const toast = useToast();
  const saved = report.review;
  const [status, setStatus] = useState(saved?.status || '');
  const [notes, setNotes] = useState(saved?.notes || '');
  const [verdicts, setVerdicts] = useState(
    Object.fromEntries((saved?.verdicts || []).map((v) => [v.label, v.verdict])));
  const [error, setError] = useState(null);
  const [busy, setBusy] = useState(false);

  // Ask about flagged findings, plus anything already judged.
  const labels = [...new Set([...report.predicted_findings.map((f) => f.label), ...Object.keys(verdicts)])];

  const submit = async (event) => {
    event.preventDefault();
    setError(null);
    setBusy(true);
    try {
      const chosen = Object.entries(verdicts).filter(([, v]) => v).map(([label, verdict]) => ({ label, verdict }));
      onSaved(await reportsApi.review(report.report_id, { status, notes, verdicts: chosen }));
      toast('Review saved.');
    } catch (e) {
      setError(e);
    } finally {
      setBusy(false);
    }
  };

  return (
    <form className="card" onSubmit={submit}>
      <h2>Clinician review</h2>
      {saved && <p className="muted">Last recorded by {saved.reviewer_name}, {formatDateTime(saved.reviewed_at)}.</p>}
      <ErrorAlert error={error} />
      <SelectField className="filter" label="Assessment" required placeholder="Choose…" options={STATUSES}
        value={status} onChange={(e) => setStatus(e.target.value)} />
      <div className="grid">
        {labels.map((label) => (
          <SelectField key={label} label={label} placeholder="No verdict" options={Object.entries(VERDICTS)}
            value={verdicts[label] || ''} onChange={(e) => setVerdicts({ ...verdicts, [label]: e.target.value })} />
        ))}
      </div>
      <label className="field">
        <span>Notes (included in the PDF)</span>
        <textarea rows={4} maxLength={2000} value={notes} onChange={(e) => setNotes(e.target.value)} />
      </label>
      <button className="button" disabled={busy}>{busy ? 'Saving…' : 'Save review'}</button>
    </form>
  );
}
