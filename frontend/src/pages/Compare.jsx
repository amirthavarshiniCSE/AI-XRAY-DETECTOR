import { useSearchParams } from 'react-router-dom';
import { patientsApi, reportsApi } from '../api';
import PatientSelect from '../components/patients/PatientSelect';
import AuthImage from '../components/reports/AuthImage';
import ErrorAlert from '../components/ui/ErrorAlert';
import SelectField from '../components/ui/SelectField';
import Spinner from '../components/ui/Spinner';
import { useLoad } from '../hooks/useLoad';
import { formatDateTime, percent } from '../utils/format';

function ScoreChanges({ a, b }) {
  const earlier = Object.fromEntries(a.prediction_scores.map((s) => [s.label, s.probability]));
  return (
    <>
      {a.model_version !== b.model_version && (
        <p className="alert warning">These results come from different model versions; the scores are not comparable.</p>
      )}
      <div className="table-wrap">
        <table>
          <thead><tr><th>Category</th><th>First</th><th>Second</th><th>Change</th></tr></thead>
          <tbody>
            {b.prediction_scores.filter((s) => s.label in earlier).map((s) => {
              const change = (s.probability - earlier[s.label]) * 100;
              return (
                <tr key={s.label}>
                  <td>{s.label}</td><td>{percent(earlier[s.label])}</td><td>{percent(s.probability)}</td>
                  <td>{change > 0 ? '+' : ''}{change.toFixed(1)} points</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
      <p className="muted">A change in model score does not by itself show that a condition has changed.</p>
    </>
  );
}

export default function Compare() {
  const [params, setParams] = useSearchParams();
  const [patient, a, b] = ['patient', 'a', 'b'].map((k) => params.get(k) || '');
  const patients = useLoad(patientsApi.all);
  const history = useLoad(
    () => (patient ? reportsApi.history({ patient_id: patient, page_size: 200 }) : Promise.resolve(null)), [patient]);
  const pair = useLoad(
    () => (a && b ? Promise.all([reportsApi.get(a), reportsApi.get(b)]) : Promise.resolve(null)), [a, b]);

  const set = (changes) =>
    setParams(Object.fromEntries(Object.entries({ patient, a, b, ...changes }).filter(([, v]) => v)));
  const options = (history.data?.items || []).map((i) =>
    [i.report_id, `${i.examination_date} · ${formatDateTime(i.created_at)}`]);

  return (
    <>
      <h1>Compare two analyses</h1>
      <div className="grid filter-row">
        <PatientSelect patients={patients.data || []} value={patient}
          onChange={(value) => set({ patient: value, a: '', b: '' })} />
        <SelectField label="First analysis" placeholder="Choose…" options={options} value={a}
          onChange={(e) => set({ a: e.target.value })} />
        <SelectField label="Second analysis" placeholder="Choose…" options={options} value={b}
          onChange={(e) => set({ b: e.target.value })} />
      </div>
      <ErrorAlert error={patients.error || history.error || pair.error} />
      {a && b && pair.loading && <Spinner />}
      {a && b && !pair.loading && pair.data && (
        <>
          <div className="grid">
            {pair.data.map((report, i) => (
              <figure className="card" key={`${report.report_id}-${i}`}>
                <AuthImage reportId={report.report_id} kind="original" alt={i ? 'Second X-ray' : 'First X-ray'} />
                <figcaption>{i ? 'Second' : 'First'}: examined {report.patient_snapshot.examination_date}</figcaption>
              </figure>
            ))}
          </div>
          <ScoreChanges a={pair.data[0]} b={pair.data[1]} />
        </>
      )}
    </>
  );
}
