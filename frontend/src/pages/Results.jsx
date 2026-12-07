import { useState } from 'react';
import { Link, useNavigate, useParams } from 'react-router-dom';
import { reportsApi } from '../api';
import ClinicalNotes from '../components/reports/ClinicalNotes';
import FindingsCard from '../components/reports/FindingsCard';
import GradcamViewer from '../components/reports/GradcamViewer';
import ReviewPanel from '../components/reports/ReviewPanel';
import Alert from '../components/ui/Alert';
import ConfirmDialog from '../components/ui/ConfirmDialog';
import ErrorAlert from '../components/ui/ErrorAlert';
import Spinner from '../components/ui/Spinner';
import StatusBadge from '../components/ui/StatusBadge';
import { useToast } from '../context/Toast';
import { useLoad } from '../hooks/useLoad';
import { formatDateTime } from '../utils/format';

export default function Results() {
  const { reportId } = useParams();
  const navigate = useNavigate();
  const toast = useToast();
  const { data: report, error, loading, setData } = useLoad(() => reportsApi.get(reportId), [reportId]);
  const [asking, setAsking] = useState(false);
  const [deleteError, setDeleteError] = useState(null);

  if (loading) return <Spinner />;
  if (error) return <ErrorAlert error={error} />;
  const patient = report.patient_snapshot;

  const remove = async () => {
    setAsking(false);
    try {
      await reportsApi.remove(reportId);
      toast('Analysis deleted.');
      navigate('/history');
    } catch (e) {
      setDeleteError(e);
    }
  };

  return (
    <>
      <h1>Screening result</h1>
      <Alert kind="warning"><strong>AI-generated screening prediction — not a confirmed diagnosis.</strong></Alert>
      <ErrorAlert error={deleteError} />
      <section className="card">
        <h2>{patient.name} <StatusBadge status={report.review?.status || 'pending'} /></h2>
        <p>Patient ID {patient.patient_id} · Age {patient.age} · Examination date {patient.examination_date}</p>
        <p className="muted">
          Report {report.report_id} · {formatDateTime(report.created_at)} · {report.model_name} {report.model_version}
        </p>
      </section>
      <FindingsCard report={report} />
      <GradcamViewer key={report.report_id} report={report} />
      <ClinicalNotes report={report} />
      <ReviewPanel key={`review-${report.report_id}`} report={report} onSaved={setData} />
      <div className="actions">
        <Link className="button" to={`/reports/${reportId}/download`}>PDF report</Link>
        <Link className="button secondary" to={`/history?patient=${report.patient_id}`}>Patient history</Link>
        <Link className="button secondary" to={`/compare?patient=${report.patient_id}&a=${reportId}`}>Compare</Link>
        <button className="button danger" onClick={() => setAsking(true)}>Delete analysis</button>
      </div>
      <ConfirmDialog open={asking} title="Delete analysis?" message="Its images and report are permanently removed."
        onCancel={() => setAsking(false)} onConfirm={remove} />
    </>
  );
}
