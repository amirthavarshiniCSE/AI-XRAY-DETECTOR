import { StrictMode } from 'react';
import { createRoot } from 'react-dom/client';
import { BrowserRouter, Route, Routes } from 'react-router-dom';
import Layout from './components/layout/Layout';
import Protected from './components/layout/Protected';
import { AuthProvider } from './context/Auth';
import { ToastProvider } from './context/Toast';
import Account from './pages/Account';
import Activity from './pages/Activity';
import Analytics from './pages/Analytics';
import Analyzing from './pages/Analyzing';
import Compare from './pages/Compare';
import Dashboard from './pages/Dashboard';
import Download from './pages/Download';
import History from './pages/History';
import Landing from './pages/Landing';
import Login from './pages/Login';
import Patients from './pages/Patients';
import Register from './pages/Register';
import Results from './pages/Results';
import Upload from './pages/Upload';
import './styles/base.css';
import './styles/layout.css';
import './styles/forms.css';
import './styles/components.css';
import './styles/reports.css';
import './styles/charts.css';

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <BrowserRouter>
      <AuthProvider>
        <ToastProvider>
        <Routes>
          <Route element={<Layout />}>
            <Route index element={<Landing />} />
            <Route path="login" element={<Login />} />
            <Route path="register" element={<Register />} />
            <Route element={<Protected />}>
              <Route path="dashboard" element={<Dashboard />} />
              <Route path="patients" element={<Patients />} />
              <Route path="upload" element={<Upload />} />
              <Route path="analyzing" element={<Analyzing />} />
              <Route path="reports/:reportId" element={<Results />} />
              <Route path="reports/:reportId/download" element={<Download />} />
              <Route path="history" element={<History />} />
              <Route path="compare" element={<Compare />} />
              <Route path="analytics" element={<Analytics />} />
              <Route path="activity" element={<Activity />} />
              <Route path="account" element={<Account />} />
            </Route>
            <Route path="*" element={<Landing />} />
          </Route>
        </Routes>
        </ToastProvider>
      </AuthProvider>
    </BrowserRouter>
  </StrictMode>,
);
