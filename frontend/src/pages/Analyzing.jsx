import { useEffect, useState } from 'react';
import { Link, Navigate, useNavigate } from 'react-router-dom';
import { clearAnalysis, currentAnalysis } from '../api/analysisJob';
import ErrorAlert from '../components/ui/ErrorAlert';
import Spinner from '../components/ui/Spinner';

export default function Analyzing() {
  const navigate = useNavigate();
  const [job] = useState(currentAnalysis);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (!job) return;
    let current = true;
    job.promise
      .then((result) => {
        if (!current) return;
        clearAnalysis();
        navigate(`/reports/${result.report_id}`, { replace: true });
      })
      .catch((e) => current && setError(e));
    return () => {
      current = false;
    };
  }, [job]);

  if (!job) return <Navigate to="/upload" replace />;
  return (
    <div className="card narrow center">
      <h1>{error ? 'Analysis failed' : 'Analysing X-ray'}</h1>
      {error ? (
        <>
          <ErrorAlert error={error} />
          <Link className="button" to={`/upload?patient=${job.patientId}`}>Try again</Link>
        </>
      ) : (
        <Spinner label="Running the model and generating the heatmap. Please keep this page open." />
      )}
    </div>
  );
}
