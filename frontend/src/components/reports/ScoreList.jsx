import { percent } from '../../utils/format';

export default function ScoreList({ report }) {
  const flagged = new Set(report.predicted_findings.map((f) => f.label));
  const scores = [...report.prediction_scores].sort((a, b) => b.probability - a.probability);
  return (
    <ul className="scores">
      {scores.map((s) => (
        <li key={s.label} className={flagged.has(s.label) ? 'flagged' : ''}>
          <span>{s.label}{flagged.has(s.label) ? ' (flagged)' : ''}</span>
          <meter min="0" max="1" value={s.probability} aria-label={`${s.label} probability`} />
          <span>{percent(s.probability)}</span>
        </li>
      ))}
    </ul>
  );
}
