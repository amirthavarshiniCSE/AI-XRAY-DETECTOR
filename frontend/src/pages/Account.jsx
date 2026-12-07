import DeleteAccountForm from '../components/account/DeleteAccountForm';
import PasswordForm from '../components/account/PasswordForm';
import ProfileForm from '../components/account/ProfileForm';

export default function Account() {
  return (
    <>
      <h1>Account settings</h1>
      <div className="grid">
        <ProfileForm />
        <PasswordForm />
      </div>
      <DeleteAccountForm />
    </>
  );
}
