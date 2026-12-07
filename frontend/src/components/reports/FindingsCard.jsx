import ScoreList from './ScoreList';

export default function FindingsCard({ report }) {
  return (
    <section className="card">
      <h2>Predicted findings</h2>
      {report.predicted_findings.length ? (
        <p>{report.predicted_findings.map((f) => <span className="badge flag" key={f.label}>{f.label}</span>)}</p>
      ) : <p>No category reached its detection threshold.</p>}
      <ScoreList report={report} />
      <p className="muted">Model scores, not the clinical likelihood of disease.</p>
    </section>
  );
}
