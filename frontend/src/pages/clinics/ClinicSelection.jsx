import './Clinics.css';
import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { getMyClinics } from '../../services/clinicService';

function ClinicSelection() {
  const navigate = useNavigate();

  const [clinics, setClinics] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    let cancelled = false;

    const loadClinics = async () => {
      try {
        const data = await getMyClinics();

        if (!cancelled) {
          const results = Array.isArray(data)
            ? data
            : data.results || [];

          setClinics(results);
        }
      } catch (err) {
        if (!cancelled) {
          if (err.response?.status === 401) {
            setError('Your session has expired. Please sign in again.');
          } else {
            setError(
              err.response?.data?.detail ||
              'Unable to load your clinics. Please try again.'
            );
          }
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    };

    loadClinics();

    return () => {
      cancelled = true;
    };
  }, []);

  const handleSelectClinic = (clinic) => {
    if (!clinic.clinic_slug) {
      setError('This clinic does not have a valid identifier.');
      return;
    }

    navigate(`/clinics/${encodeURIComponent(clinic.clinic_slug)}`);
  };

  return (
    <main className="content-page clinic-page">
      <div className="content-heading">
        <span className="eyebrow">CIPHERCARE WORKSPACE</span>
        <h1>Select Your Clinic</h1>
        <p>
          Choose a clinic to access its workspace.
          Your permissions depend on your membership.
        </p>
      </div>

      {loading && (
        <div className="notice">
          Loading your clinic memberships...
        </div>
      )}

      {error && (
        <div className="error-message">
          {error}
        </div>
      )}

      {!loading && !error && clinics.length === 0 && (
        <div className="clinic-empty">
          <div className="clinic-empty-icon">+</div>
          <h2>No Active Clinic Memberships</h2>
          <p>
            Your account is not currently associated with
            an active clinic.
          </p>
          <p className="form-note">
            Contact your clinic administrator or platform
            administrator for assistance.
          </p>
        </div>
      )}

      {!loading && clinics.length > 0 && (
        <section className="clinic-list">
          {clinics.map((clinic) => (
            <article className="clinic-option" key={clinic.id}>
              <div className="clinic-option-icon">+</div>

              <div className="clinic-option-content">
                <h2>{clinic.clinic_name}</h2>

                <p>
                  {clinic.clinic_county || 'County not specified'}
                </p>

                <div className="clinic-membership-details">
                  <span>
                    Role: {clinic.role.replaceAll('_', ' ')}
                  </span>

                  {clinic.designation && (
                    <span>
                      Designation: {clinic.designation}
                    </span>
                  )}
                </div>
              </div>

              <button
                type="button"
                className="btn btn-primary clinic-select-button"
                onClick={() => handleSelectClinic(clinic)}
              >
                Select Clinic →
              </button>
            </article>
          ))}
        </section>
      )}
    </main>
  );
}

export default ClinicSelection;
