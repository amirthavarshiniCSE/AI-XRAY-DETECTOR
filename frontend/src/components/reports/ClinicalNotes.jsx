export default function ClinicalNotes({ report }) {
  return (
    <section className="card">
      <h2>Explanation of findings</h2>
      {report.explanations.length ? (
        <ul>{report.explanations.map((e) => <li key={e.label}><strong>{e.label}:</strong> {e.text}</li>)}</ul>
      ) : <p>No findings to explain.</p>}
      <h2>Recommended clinical follow-up</h2>
      <ul>{report.follow_up.map((item) => <li key={item}>{item}</li>)}</ul>
      <p className="muted">{report.disclaimer}</p>
    </section>
  );
}
