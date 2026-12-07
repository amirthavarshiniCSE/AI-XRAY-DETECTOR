import { useState } from 'react';
import { Navigate, useLocation } from 'react-router-dom';
import { useAuth } from '../../context/Auth';
import ErrorAlert from '../ui/ErrorAlert';
import Field from '../ui/Field';

export const EMAIL = { name: 'email', label: 'Email', type: 'email', autoComplete: 'email' };

export default function AuthForm({ title, fields, submitLabel, onSubmit, footer }) {
  const { user } = useAuth();
  const location = useLocation();
  const [values, setValues] = useState(Object.fromEntries(fields.map((f) => [f.name, ''])));
  const [error, setError] = useState(null);
  const [busy, setBusy] = useState(false);

  if (user) return <Navigate to={location.state?.from || '/dashboard'} replace />;

  const submit = async (event) => {
    event.preventDefault();
    setError(null);
    if ('confirm_password' in values && values.password !== values.confirm_password) {
      setError(new Error('Passwords do not match.'));
      return;
    }
    setBusy(true);
    try {
      await onSubmit(values);
    } catch (e) {
      setError(e);
      setBusy(false);
    }
  };

  return (
    <div className="card narrow">
      <h1>{title}</h1>
      <ErrorAlert error={error} />
      <form onSubmit={submit}>
        {fields.map((f) => (
          <Field key={f.name} {...f} required value={values[f.name]}
            onChange={(e) => setValues({ ...values, [f.name]: e.target.value })} />
        ))}
        <button className="button" disabled={busy}>{busy ? 'Please wait…' : submitLabel}</button>
      </form>
      <p>{footer}</p>
    </div>
  );
}
