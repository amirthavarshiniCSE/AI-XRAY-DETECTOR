import { useEffect, useState } from 'react';
import { Link, useNavigate, useSearchParams } from 'react-router-dom';
import { startAnalysis } from '../api/analysisJob';
import { patientsApi, reportsApi } from '../api';
import PatientSelect from '../components/patients/PatientSelect';
import Alert from '../components/ui/Alert';
import ErrorAlert from '../components/ui/ErrorAlert';
import Spinner from '../components/ui/Spinner';
import { useLoad } from '../hooks/useLoad';

const MAX_MB = Number(import.meta.env.VITE_MAX_UPLOAD_MB || 10);

export default function Upload() {
  const [params] = useSearchParams();
  const navigate = useNavigate();
  const { data, error, loading } = useLoad(() => Promise.all([patientsApi.all(), reportsApi.modelStatus()]));
  const [patientId, setPatientId] = useState(params.get('patient') || '');
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [fileError, setFileError] = useState('');

  useEffect(() => {
    if (!file) return setPreview(null);
    const url = URL.createObjectURL(file);
    setPreview(url);
    return () => URL.revokeObjectURL(url);
  }, [file]);

  if (loading) return <Spinner />;
  if (error) return <ErrorAlert error={error} />;
  const [patients, model] = data;
  const patient = patients.find((p) => p.patient_id === patientId);

  // Convenience checks only; the server validates the file content again.
  const choose = (event) => {
    const chosen = event.target.files[0];
    event.target.value = '';
    if (!chosen) return;
    setFileError('');
    if (!/\.(jpe?g|png)$/i.test(chosen.name) || !['image/jpeg', 'image/png'].includes(chosen.type)) {
      return setFileError('Only JPG, JPEG and PNG images are accepted.');
    }
    if (chosen.size > MAX_MB * 1024 * 1024) return setFileError(`The image must be at most ${MAX_MB} MB.`);
    setFile(chosen);
  };

  const submit = (event) => {
    event.preventDefault();
    startAnalysis(patientId, file);
    navigate('/analyzing');
  };

  return (
    <>
      <h1>New X-ray analysis</h1>
      {!model.ready && <Alert kind="warning">Analysis is unavailable. {model.message}</Alert>}
      {patients.length === 0 ? (
        <Alert kind="warning">Add a patient first. <Link to="/patients">Go to patients</Link></Alert>
      ) : (
        <form className="card" onSubmit={submit}>
          <PatientSelect required patients={patients} value={patientId} onChange={setPatientId} />
          {patient && (
            <p>Age {patient.age} · Examination date {patient.examination_date} · <Link to="/patients">Edit details</Link></p>
          )}
          <label className="field">
            <span>{file ? 'Replace image' : 'Chest X-ray image'}</span>
            <input type="file" accept=".jpg,.jpeg,.png,image/jpeg,image/png" onChange={choose} />
            <small>JPG, JPEG or PNG, up to {MAX_MB} MB.</small>
          </label>
          <Alert>{fileError}</Alert>
          {preview && (
            <figure className="preview">
              <img className="xray" src={preview} alt="Preview of the selected X-ray" />
              <figcaption>
                {file.name} <button type="button" className="link danger" onClick={() => setFile(null)}>Remove</button>
              </figcaption>
            </figure>
          )}
          <button className="button" disabled={!file || !patient || !model.ready}>Analyse X-ray</button>
        </form>
      )}
    </>
  );
}
