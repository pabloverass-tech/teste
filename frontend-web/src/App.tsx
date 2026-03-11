import { Navigate, Route, Routes } from 'react-router-dom';

import Layout from './components/Layout';
import { useAuth } from './lib/auth-context';
import AccountPage from './pages/AccountPage';
import DashboardPage from './pages/DashboardPage';
import InstructorsPage from './pages/InstructorsPage';
import LessonsPage from './pages/LessonsPage';
import LoginPage from './pages/LoginPage';
import OAuthCallbackPage from './pages/OAuthCallbackPage';
import ReportsPage from './pages/ReportsPage';
import StudentsPage from './pages/StudentsPage';
import UsersPage from './pages/UsersPage';
import VehiclesPage from './pages/VehiclesPage';

function PrivateLayout({ children }: { children: React.ReactNode }) {
  const { user, loading } = useAuth();
  if (loading) {
    return <div className="card">Carregando...</div>;
  }
  if (!user) {
    return <Navigate to="/login" replace />;
  }

  return <Layout>{children}</Layout>;
}

function AdminLayout({ children }: { children: React.ReactNode }) {
  const { user, loading } = useAuth();
  if (loading) {
    return <div className="card">Carregando...</div>;
  }
  if (!user) {
    return <Navigate to="/login" replace />;
  }
  if (user.role !== 'admin') {
    return <Navigate to="/lessons" replace />;
  }
  return <Layout>{children}</Layout>;
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<LoginPage />} />
      <Route path="/oauth/google/callback" element={<OAuthCallbackPage />} />
      <Route
        path="/"
        element={
          <AdminLayout>
            <DashboardPage />
          </AdminLayout>
        }
      />
      <Route
        path="/students"
        element={
          <AdminLayout>
            <StudentsPage />
          </AdminLayout>
        }
      />
      <Route
        path="/instructors"
        element={
          <AdminLayout>
            <InstructorsPage />
          </AdminLayout>
        }
      />
      <Route
        path="/vehicles"
        element={
          <AdminLayout>
            <VehiclesPage />
          </AdminLayout>
        }
      />
      <Route
        path="/users"
        element={
          <AdminLayout>
            <UsersPage />
          </AdminLayout>
        }
      />
      <Route
        path="/reports"
        element={
          <AdminLayout>
            <ReportsPage />
          </AdminLayout>
        }
      />
      <Route
        path="/lessons"
        element={
          <PrivateLayout>
            <LessonsPage />
          </PrivateLayout>
        }
      />
      <Route
        path="/account"
        element={
          <PrivateLayout>
            <AccountPage />
          </PrivateLayout>
        }
      />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
