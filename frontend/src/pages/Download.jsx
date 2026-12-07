import { useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { reportsApi } from '../api';
import Alert from '../components/ui/Alert';
import ErrorAlert from '../components/ui/ErrorAlert';
import Spinner from '../components/ui/Spinner';
import { useLoad } from '../hooks/useLoad';

export default function Download() {
  const { reportId } = useParams();
  const { data: report, error, loading } = useLoad(() => reportsApi.get(reportId), [reportId]);
  const [status, setStatus] = useState({ busy: false, done: false, error: null });

  if (loading) return <Spinner />;
  if (error) return <ErrorAlert error={error} />;

  const download = async () => {
    setStatus({ busy: true, done: false, error: null });
    try {
      const url = URL.createObjectURL(await reportsApi.pdf(reportId));
      const link = Object.assign(document.createElement('a'), { href: url, download: `${reportId}.pdf` });
      document.body.append(link);
      link.click();
      link.remove();
      setTimeout(() => URL.revokeObjectURL(url), 10000);
      setStatus({ busy: false, done: true, error: null });
    } catch (e) {
      setStatus({ busy: false, done: false, error: e });
    }
  };

  return (
    <div className="card narrow center">
      <h1>Medical report</h1>
      <p>{report.patient_snapshot.name} · {report.patient_snapshot.patient_id}</p>
      <p className="muted">{reportId}</p>
      <ErrorAlert error={status.error} />
      {status.done && <Alert kind="success">Report downloaded.</Alert>}
      <button className="button" onClick={download} disabled={status.busy}>
        {status.busy ? 'Preparing…' : 'Download PDF'}
      </button>
      <p>The file contains confidential patient information. Store and share it accordingly.</p>
      <Link to={`/reports/${reportId}`}>Back to result</Link>
    </div>
  );
}
