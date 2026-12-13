import { useCallback, useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import api from '../../services/api';

function StaffAppointments() {
  const [appointments, setAppointments] = useState([]);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);

  const loadAppointments = useCallback(async () => {
    setLoading(true);
    setError('');

    try {
      const response = await api.get('staff/appointments/');
      setAppointments(
        Array.isArray(response.data) ? response.data : response.data.results || []
      );
    } catch (err) {
      setError(
        err.response?.status === 401 || err.response?.status === 403
          ? 'Access denied. Sign in using a staff administrator account.'
          : 'Unable to retrieve appointments. Check the backend connection.'
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadAppointments();
  }, [loadAppointments]);

  const updateStatus = async (id, status) => {
    try {
      await api.patch(`staff/appointments/${id}/`, { status });
      await loadAppointments();
    } catch (err) {
      setError('Could not update appointment status. Please try again.');
    }
  };

  return (
    <main className="content-page">
      <div className="dashboard-heading">
        <div>
          <span className="eyebrow">CLINIC OPERATIONS</span>
          <h1>Appointment Management</h1>
          <p>Review incoming appointment requests and update their status.</p>
        </div>
        <Link to="/staff/dashboard" className="btn btn-outline">
          Dashboard
        </Link>
      </div>

      {error && <div className="error-message">{error}</div>}

      {loading ? (
        <p className="notice">Loading appointments...</p>
      ) : appointments.length === 0 ? (
        <p className="notice">No appointment requests found.</p>
      ) : (
        <div className="table-wrapper">
          <table className="appointments-table">
            <thead>
              <tr>
                <th>Patient</th>
                <th>Service</th>
                <th>Date</th>
                <th>Time</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {appointments.map((appointment) => (
                <tr key={appointment.id}>
                  <td>
                    <strong>{appointment.patient_name}</strong>
                    <small>{appointment.patient_email}</small>
                    <small>{appointment.patient_phone}</small>
                  </td>
                  <td>{appointment.service_name || appointment.service}</td>
                  <td>{appointment.appointment_date}</td>
                  <td>{appointment.appointment_time}</td>
                  <td>
                    <span className={`status status-${appointment.status?.toLowerCase()}`}>
                      {appointment.status}
                    </span>
                  </td>
                  <td>
                    <div className="table-actions">
                      <button onClick={() => updateStatus(appointment.id, 'CONFIRMED')}>
                        Confirm
                      </button>
                      <button onClick={() => updateStatus(appointment.id, 'REJECTED')}>
                        Reject
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <button className="btn btn-outline refresh-button" onClick={loadAppointments}>
        Refresh Appointments
      </button>
    </main>
  );
}

export default StaffAppointments;
