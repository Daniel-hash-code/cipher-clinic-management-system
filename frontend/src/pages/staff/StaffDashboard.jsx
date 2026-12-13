import { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import api from '../../services/api';
import { logout } from '../../services/authService';

function StaffDashboard() {
  const [data, setData] = useState(null);
  const [error, setError] = useState('');
  const navigate = useNavigate();

  useEffect(() => {
    api.get('staff/dashboard/')
      .then((response) => setData(response.data))
      .catch((err) => {
        if (err.response?.status === 401 || err.response?.status === 403) {
          setError('You need an authenticated staff administrator account to access this dashboard.');
        } else {
          setError('Unable to load dashboard data. Check that the backend is running.');
        }
      });
  }, []);

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <main className="content-page">
      <div className="dashboard-heading">
        <div>
          <span className="eyebrow">CIPHERCARE ADMINISTRATION</span>
          <h1>Staff Dashboard</h1>
          <p>Overview of clinic operations.</p>
        </div>
        <button className="btn btn-outline" onClick={handleLogout}>Logout</button>
      </div>

      {error && <div className="error-message">{error}</div>}

      {data && (
        <section className="dashboard-data">
          {Object.entries(data).map(([key, value]) => (
            <article className="dashboard-card" key={key}>
              <span>{key.replaceAll('_', ' ')}</span>
              <strong>
                {typeof value === 'object' ? JSON.stringify(value) : String(value)}
              </strong>
            </article>
          ))}
        </section>
      )}

      <div className="dashboard-links">
        <Link className="btn btn-primary" to="/staff/appointments">
          Manage Appointments →
        </Link>
        <Link className="btn btn-outline" to="/services">
          View Public Services
        </Link>
      </div>
    </main>
  );
}

export default StaffDashboard;
