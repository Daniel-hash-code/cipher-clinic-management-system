import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import api from '../../services/api';

function Services() {
  const [services, setServices] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    api.get('services/')
      .then((response) => {
        setServices(Array.isArray(response.data) ? response.data : response.data.results || []);
      })
      .catch(() => setError('Unable to load services. Please try again later.'))
      .finally(() => setLoading(false));
  }, []);

  return (
    <main className="content-page">
      <div className="content-heading">
        <span className="eyebrow">CIPHERCARE SERVICES</span>
        <h1>Our Healthcare Services</h1>
        <p>Explore available services and request an appointment.</p>
      </div>

      {loading && <p className="notice">Loading available services...</p>}
      {error && <p className="error-message">{error}</p>}

      {!loading && !error && services.length === 0 && (
        <p className="notice">No services are currently available.</p>
      )}

      <div className="service-grid">
        {services.map((service) => (
          <article className="service-card" key={service.id}>
            <div className="service-icon">✚</div>
            <h3>{service.name}</h3>
            <p>{service.description}</p>
            <div className="service-details">
              <span>{service.duration_minutes} minutes</span>
              <strong>
                {service.price != null ? `KSh ${service.price}` : 'Contact clinic'}
              </strong>
            </div>
            {service.clinic ? (
              <Link
                to={`/appointments/book?clinic=${service.clinic}&service=${service.id}`}
                className="btn btn-primary"
              >
                Book this service
              </Link>
            ) : (
              <p className="notice">
                Clinic assignment is required before booking this service.
              </p>
            )}
          </article>
        ))}
      </div>
    </main>
  );
}

export default Services;
