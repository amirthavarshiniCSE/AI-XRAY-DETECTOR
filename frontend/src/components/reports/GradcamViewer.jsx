import { useState } from 'react';
import { reportsApi } from '../../api';
import ErrorAlert from '../ui/ErrorAlert';
import SelectField from '../ui/SelectField';
import Spinner from '../ui/Spinner';
import AuthImage from './AuthImage';

const VIEWS = [['original', 'Original X-ray'], ['heatmap', 'Grad-CAM heatmap'], ['overlay', 'Heatmap overlay']];

export default function GradcamViewer({ report }) {
  const [chosen, setChosen] = useState(null); // an on-demand heatmap, or null for the default one
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(null);

  const choose = async (label) => {
    setError(null);
    if (!label) return setChosen(null);
    setBusy(true);
    try {
      setChosen(await reportsApi.makeHeatmap(report.report_id, label));
    } catch (e) {
      setError(e);
    } finally {
      setBusy(false);
    }
  };

  return (
    <section className="card">
      <h2>Explainable AI (Grad-CAM)</h2>
      <SelectField className="filter" label="Explain category" disabled={busy}
        placeholder={`Default: ${report.gradcam.target_label}`}
        value={chosen?.label || ''} onChange={(e) => choose(e.target.value)}
        options={report.prediction_scores.map((s) => [s.label, s.label])} />
      <ErrorAlert error={error} />
      {busy ? <Spinner label="Generating heatmap…" /> : (
        <div className="grid">
          {VIEWS.map(([kind, label]) => (
            <figure key={kind}>
              <AuthImage reportId={report.report_id} kind={kind} alt={label}
                index={chosen && kind !== 'original' ? chosen.index : null} />
              <figcaption>{label}</figcaption>
            </figure>
          ))}
        </div>
      )}
      <p>{chosen ? chosen.text : report.gradcam_text}</p>
    </section>
  );
}
