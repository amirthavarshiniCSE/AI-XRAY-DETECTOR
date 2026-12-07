import { useState } from 'react';
import { accountApi } from '../../api';
import { useAuth } from '../../context/Auth';
import { useToast } from '../../context/Toast';
import ErrorAlert from '../ui/ErrorAlert';
import Field from '../ui/Field';

const EMPTY = { current_password: '', new_password: '', confirm_password: '' };
const FIELDS = [['current_password', 'Current password', 'current-password'],
  ['new_password', 'New password', 'new-password'], ['confirm_password', 'Confirm new password', 'new-password']];

export default function PasswordForm() {
  const { start } = useAuth();
  const toast = useToast();
  const [values, setValues] = useState(EMPTY);
  const [error, setError] = useState(null);

  const submit = async (event) => {
    event.preventDefault();
    setError(null);
    try {
      start(await accountApi.changePassword(values));
      setValues(EMPTY);
      toast('Password changed. Other sessions were signed out.');
    } catch (e) {
      setError(e);
    }
  };

  return (
    <form className="card" onSubmit={submit}>
      <h2>Change password</h2>
      <ErrorAlert error={error} />
      {FIELDS.map(([name, label, autoComplete]) => (
        <Field key={name} label={label} type="password" required autoComplete={autoComplete} value={values[name]}
          onChange={(e) => setValues({ ...values, [name]: e.target.value })} />
      ))}
      <button className="button">Change password</button>
    </form>
  );
}
