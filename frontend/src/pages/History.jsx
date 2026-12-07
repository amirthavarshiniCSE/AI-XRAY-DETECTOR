import { useSearchParams } from 'react-router-dom';
import { patientsApi, reportsApi } from '../api';
import PatientSelect from '../components/patients/PatientSelect';
import HistoryTable from '../components/reports/HistoryTable';
import ErrorAlert from '../components/ui/ErrorAlert';
import Pagination from '../components/ui/Pagination';
import SelectField from '../components/ui/SelectField';
import Spinner from '../components/ui/Spinner';
import { useLoad } from '../hooks/useLoad';
import { REVIEW_STATUS } from '../utils/labels';

export default function History() {
  const [params, setParams] = useSearchParams();
  const patient = params.get('patient') || '';
  const review = params.get('review') || '';
  const page = Math.max(1, Number(params.get('page')) || 1);
  const patients = useLoad(patientsApi.all);
  const history = useLoad(
    () => reportsApi.history({ patient_id: patient, review_status: review, page }), [patient, review, page]);

  const go = (changes) => {
    const next = { patient, review, page: '', ...changes };
    setParams(Object.fromEntries(Object.entries(next).filter(([, v]) => v)));
  };

  return (
    <>
      <h1>Prediction history</h1>
      <div className="grid filter-row">
        <PatientSelect patients={patients.data || []} value={patient} placeholder="All patients"
          onChange={(value) => go({ patient: value })} />
        <SelectField label="Review status" placeholder="Any status" options={Object.entries(REVIEW_STATUS)}
          value={review} onChange={(e) => go({ review: e.target.value })} />
      </div>
      <ErrorAlert error={history.error || patients.error} />
      {history.loading ? <Spinner /> : history.data && <HistoryTable items={history.data.items} />}
      <Pagination data={history.data} onChange={(value) => go({ page: String(value) })} />
    </>
  );
}
