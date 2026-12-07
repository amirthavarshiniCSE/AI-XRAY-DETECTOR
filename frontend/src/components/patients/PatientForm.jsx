import { useEffect, useState } from 'react';
import { today } from '../../utils/format';
import ErrorAlert from '../ui/ErrorAlert';
import Field from '../ui/Field';
import SelectField from '../ui/SelectField';

const empty = () => ({ patient_id: '', name: '', age: '', gender: '', email: '', examination_date: today() });
const GENDERS = [['female', 'Female'], ['male', 'Male'], ['other', 'Other']];

export default function PatientForm({ patient, onSave, onCancel }) {
  const [form, setForm] = useState(empty);
  const [error, setError] = useState(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    setError(null);
    setForm(patient ? { ...patient, gender: patient.gender || '', email: patient.email || '' } : empty());
  }, [patient]);

  const bind = (name) => ({ value: form[name], onChange: (e) => setForm({ ...form, [name]: e.target.value }) });

  const submit = async (event) => {
    event.preventDefault();
    setError(null);
    setBusy(true);
    try {
      await onSave({ ...form, age: Number(form.age) });
      setForm(empty());
    } catch (e) {
      setError(e);
    } finally {
      setBusy(false);
    }
  };

  return (
    <form className="card" onSubmit={submit}>
      <h2>{patient ? `Edit patient ${patient.patient_id}` : 'Add a patient'}</h2>
      <ErrorAlert error={error} />
      <div className="grid">
        <Field label="Patient ID" required disabled={Boolean(patient)} maxLength={40}
          pattern="[A-Za-z0-9][A-Za-z0-9._\-]*" hint="Letters, numbers, dot, dash, underscore." {...bind('patient_id')} />
        <Field label="Patient name" required maxLength={100} {...bind('name')} />
        <Field label="Age" type="number" required min={0} max={130} {...bind('age')} />
        <SelectField label="Gender (optional)" placeholder="Not recorded" options={GENDERS} {...bind('gender')} />
        <Field label="Email (optional)" type="email" {...bind('email')} />
        <Field label="Examination date" type="date" required max={today()} {...bind('examination_date')} />
      </div>
      <div className="actions">
        <button className="button" disabled={busy}>{patient ? 'Save changes' : 'Save patient'}</button>
        {patient && <button type="button" className="button secondary" onClick={onCancel}>Cancel</button>}
      </div>
    </form>
  );
}
