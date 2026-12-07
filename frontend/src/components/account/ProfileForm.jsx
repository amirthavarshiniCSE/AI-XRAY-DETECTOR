import { useState } from 'react';
import { accountApi } from '../../api';
import { useAuth } from '../../context/Auth';
import { useToast } from '../../context/Toast';
import ErrorAlert from '../ui/ErrorAlert';
import Field from '../ui/Field';

export default function ProfileForm() {
  const { user, setUser } = useAuth();
  const toast = useToast();
  const [name, setName] = useState(user.name);
  const [error, setError] = useState(null);

  const submit = async (event) => {
    event.preventDefault();
    setError(null);
    try {
      setUser(await accountApi.updateProfile({ name }));
      toast('Profile updated.');
    } catch (e) {
      setError(e);
    }
  };

  return (
    <form className="card" onSubmit={submit}>
      <h2>Profile</h2>
      <p className="muted">{user.email}</p>
      <ErrorAlert error={error} />
      <Field label="Full name" required minLength={2} maxLength={100} value={name} onChange={(e) => setName(e.target.value)} />
      <button className="button">Save profile</button>
    </form>
  );
}
