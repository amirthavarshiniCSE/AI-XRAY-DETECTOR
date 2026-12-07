import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { authApi } from '../../api';
import { useAuth } from '../../context/Auth';
import ConfirmDialog from '../ui/ConfirmDialog';
import ErrorAlert from '../ui/ErrorAlert';
import Field from '../ui/Field';

export default function DeleteAccountForm() {
  const { clear } = useAuth();
  const navigate = useNavigate();
  const [password, setPassword] = useState('');
  const [asking, setAsking] = useState(false);
  const [error, setError] = useState(null);

  const remove = async () => {
    setAsking(false);
    setError(null);
    try {
      await authApi.deleteAccount(password);
      navigate('/');
      clear();
    } catch (e) {
      setError(e);
    }
  };

  return (
    <form className="card danger-zone" onSubmit={(e) => { e.preventDefault(); setAsking(true); }}>
      <h2>Delete account and data</h2>
      <p>Permanently removes your account, patient records, uploaded images, reports and activity log.</p>
      <ErrorAlert error={error} />
      <Field label="Confirm with your password" type="password" required autoComplete="current-password"
        value={password} onChange={(e) => setPassword(e.target.value)} />
      <button className="button danger">Delete everything</button>
      <ConfirmDialog open={asking} title="Delete everything?" message="This cannot be undone."
        onCancel={() => setAsking(false)} onConfirm={remove} />
    </form>
  );
}
