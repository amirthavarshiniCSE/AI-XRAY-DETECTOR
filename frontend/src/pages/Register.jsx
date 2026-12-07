import { Link } from 'react-router-dom';
import AuthForm, { EMAIL } from '../components/account/AuthForm';
import { useAuth } from '../context/Auth';

export default function Register() {
  const { register } = useAuth();
  const password = { type: 'password', autoComplete: 'new-password', minLength: 8 };
  return (
    <AuthForm title="Create your account" submitLabel="Register" onSubmit={register}
      fields={[
        { name: 'name', label: 'Full name', autoComplete: 'name', minLength: 2, maxLength: 100 },
        EMAIL,
        { name: 'password', label: 'Password', hint: 'At least 8 characters, with a letter and a number.', ...password },
        { name: 'confirm_password', label: 'Confirm password', ...password },
      ]}
      footer={<>Already registered? <Link to="/login">Log in</Link></>} />
  );
}
