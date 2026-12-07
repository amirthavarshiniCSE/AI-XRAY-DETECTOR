import { Link, NavLink, useNavigate } from 'react-router-dom';
import { useAuth } from '../../context/Auth';

const LINKS = [['/dashboard', 'Dashboard'], ['/patients', 'Patients'], ['/upload', 'New analysis'],
  ['/history', 'History'], ['/analytics', 'Analytics'], ['/activity', 'Activity'], ['/account', 'Account']];

export default function NavBar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const signOut = async () => {
    await logout();
    navigate('/');
  };
  const links = user ? LINKS : [['/login', 'Log in'], ['/register', 'Register']];
  return (
    <header className="topbar">
      <Link className="brand" to={user ? '/dashboard' : '/'}><span aria-hidden="true">✚</span> ChestVision AI</Link>
      <nav aria-label="Main">
        {links.map(([to, text]) => <NavLink key={to} to={to}>{text}</NavLink>)}
        {user && <button className="link" onClick={signOut}>Log out</button>}
      </nav>
    </header>
  );
}
