import { Link } from 'react-router-dom';
import AuthForm, { EMAIL } from '../components/account/AuthForm';
import { useAuth } from '../context/Auth';

export default function Login() {
  const { login } = useAuth();
  return (
    <AuthForm title="Log in" submitLabel="Log in" onSubmit={login}
      fields={[EMAIL, { name: 'password', label: 'Password', type: 'password', autoComplete: 'current-password' }]}
      footer={<>No account? <Link to="/register">Register</Link></>} />
  );
}
