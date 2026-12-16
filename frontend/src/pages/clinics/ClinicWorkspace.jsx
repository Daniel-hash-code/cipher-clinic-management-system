import './Clinics.css';
import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { getClinicContext } from '../../services/clinicService';

function ClinicWorkspace() {
  const { clinicSlug } = useParams();

  const [clinic, setClinic] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    let cancelled = false;

    const loadContext = async () => {
      setLoading(true);
      setError('');
      setClinic(null);

      try {
        const data = await getClinicContext(clinicSlug);

        if (!cancelled) {
          setClinic(data);
        }
      } catch (err) {
        if (!cancelled) {
          if (err.response?.status === 401) {
            setError('Your session has expired. Please sign in again.');
          } else if (err.response?.status === 403 ||
                     err.response?.status === 404) {
            setError(
              'You do not have active access to this clinic.'
            );
          } else {
            setError(
              err.response?.data?.detail ||
              'Unable to load this clinic workspace.'
            );
          }
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    };

    loadContext();

    return () => {
      cancelled = true;
    };
  }, [clinicSlug]);

  return (
    <main className="content-page clinic-page">
      <div className="dashboard-heading">
        <div>
          <span className="eyebrow">CLINIC WORKSPACE</span>
          <h1>{clinic?.clinic_name || 'Clinic Details'}</h1>
          <p>Clinic membership and access information.</p>
        </div>

        <Link to="/clinics" className="btn btn-outline">
          Switch Clinic
        </Link>
      </div>

      {loading && (
        <div className="notice">
          Verifying your clinic membership...
        </div>
      )}

      {error && (
        <div className="error-message">
          {error}
        </div>
      )}

      {clinic && !loading && (
        <>
          <section className="dashboard-data">
            <article className="dashboard-card">
              <span>Clinic</span>
              <strong>{clinic.clinic_name}</strong>
            </article>

            <article className="dashboard-card">
              <span>Your Role</span>
              <strong>
                {clinic.role.replaceAll('_', ' ')}
              </strong>
            </article>

            <article className="dashboard-card">
              <span>County</span>
              <strong>{clinic.clinic_county || 'Not specified'}</strong>
            </article>

            <article className="dashboard-card">
              <span>Membership Status</span>
              <strong>{clinic.status}</strong>
            </article>

            <article className="dashboard-card">
              <span>Phone</span>
              <strong>{clinic.clinic_phone || 'Not provided'}</strong>
            </article>

            <article className="dashboard-card">
              <span>Email</span>
              <strong>{clinic.clinic_email || 'Not provided'}</strong>
            </article>
          </section>

          <div className="clinic-workspace-notice">
            <h2>Clinic workspace foundation</h2>
            <p>
              Your clinic membership has been verified.
              Clinic-specific staff management, patient records,
              appointments and other modules will be connected
              here in subsequent development milestones.
            </p>
          </div>
        </>
      )}
    </main>
  );
}

export default ClinicWorkspace;
