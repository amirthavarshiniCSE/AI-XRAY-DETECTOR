import { reportsApi } from '../api';
import BarList from '../components/charts/BarList';
import ColumnChart from '../components/charts/ColumnChart';
import ErrorAlert from '../components/ui/ErrorAlert';
import Spinner from '../components/ui/Spinner';
import { useLoad } from '../hooks/useLoad';
import { REVIEW_STATUS, VERDICTS } from '../utils/labels';

const toItems = (counts, names) => Object.entries(counts).map(([key, count]) => ({ label: names[key], count }));

export default function Analytics() {
  const { data, error, loading } = useLoad(reportsApi.analytics);
  if (loading) return <Spinner />;
  if (error) return <ErrorAlert error={error} />;
  return (
    <>
      <h1>Analytics</h1>
      <p className="muted">Your own activity. These counts do not measure model accuracy.</p>
      <section className="card">
        <h2>Analyses per month</h2>
        <ColumnChart items={data.by_month.map((m) => ({ label: m.month, count: m.count }))} />
      </section>
      <section className="card">
        <h2>Most often flagged</h2>
        <BarList items={data.findings} empty="Nothing has been flagged yet." />
      </section>
      <div className="grid">
        <section className="card">
          <h2>Review status</h2>
          <BarList items={toItems(data.review_status, REVIEW_STATUS)} />
        </section>
        <section className="card">
          <h2>Reviewer verdicts</h2>
          <BarList items={toItems(data.verdicts, VERDICTS)} empty="No verdicts recorded yet." />
        </section>
      </div>
    </>
  );
}
