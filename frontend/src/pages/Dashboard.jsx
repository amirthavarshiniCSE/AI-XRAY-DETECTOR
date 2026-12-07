import { Link } from 'react-router-dom';
import { reportsApi } from '../api';
import HistoryTable from '../components/reports/HistoryTable';
import Alert from '../components/ui/Alert';
import ErrorAlert from '../components/ui/ErrorAlert';
import Spinner from '../components/ui/Spinner';
import StatCard from '../components/ui/StatCard';
import { useAuth } from '../context/Auth';
import { useLoad } from '../hooks/useLoad';

export default function Dashboard() {
  const { user } = useAuth();
  const { data, error, loading } = useLoad(() =>
    Promise.all([reportsApi.analytics(), reportsApi.history({ page_size: 5 }), reportsApi.modelStatus()]));

  if (loading) return <Spinner />;
  if (error) return <ErrorAlert error={error} />;
  const [summary, history, model] = data;

  return (
    <>
      <h1>Welcome, {user.name}</h1>
      {!model.ready && <Alert kind="warning">Analysis is unavailable. {model.message}</Alert>}
      <div className="grid">
        <StatCard value={summary.patients} label="Patients" />
        <StatCard value={summary.analyses} label="Analyses" />
        <StatCard value={summary.review_status.pending} label="Awaiting review" />
        <StatCard value={model.ready ? 'Ready' : 'Not installed'}
          label={model.ready ? `${model.model_name} ${model.model_version}` : 'AI model'} />
      </div>
      <p className="actions">
        <Link className="button" to="/upload">New analysis</Link>
        <Link className="button secondary" to="/patients">Manage patients</Link>
        <Link className="button secondary" to="/history?review=pending">Review queue</Link>
      </p>
      <h2>Recent analyses</h2>
      <HistoryTable items={history.items} />
    </>
  );
}
