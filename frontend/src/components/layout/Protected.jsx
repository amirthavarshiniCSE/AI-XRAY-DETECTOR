import { Navigate, Outlet, useLocation } from 'react-router-dom';
import { useAuth } from '../../context/Auth';
import Spinner from '../ui/Spinner';

export default function Protected() {
  const { user, loading } = useAuth();
  const location = useLocation();
  if (loading) return <Spinner label="Checking your session…" />;
  return user ? <Outlet /> : <Navigate to="/login" replace state={{ from: location.pathname }} />;
}
