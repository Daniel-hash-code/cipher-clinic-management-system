import { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import api from '../../services/api';

function BookAppointment() {
  const [searchParams] = useSearchParams();
  const [services, setServices] = useState([]);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  const [form, setForm] = useState({
    patient_name: '',
    patient_email: '',
    patient_phone: '',
    service: searchParams.get('service') || '',
    appointment_date: '',
    appointment_time: '',
    reason: '',
  });

  useEffect(() => {
    api.get('services/')
      .then((response) => {
        const data = response.data;
        setServices(Array.isArray(data) ? data : data.results || []);
      })
      .catch(() => setError('Unable to load available services.'))
      .finally(() => setLoading(false));
  }, []);

  const handleChange = (event) => {
    setForm({
      ...form,
      [event.target.name]: event.target.value,
    });
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError('');
    setMessage('');
    setSubmitting(true);

    try {
      await api.post('appointments/', {
        ...form,
        service: Number(form.service),
      });

      setMessage('Appointment request submitted successfully.');

      setForm({
        patient_name: '',
        patient_email: '',
        patient_phone: '',
        service: '',
        appointment_date: '',
        appointment_time: '',
        reason: '',
      });
    } catch (err) {
      const data = err.response?.data;

      setError(
        data
          ? JSON.stringify(data)
          : 'Appointment submission failed. Please try again.'
      );
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <main className="content-page">
      <div className="content-heading">
        <span className="eyebrow">ONLINE BOOKING</span>
        <h1>Request an Appointment</h1>
        <p>Complete the form to request a clinic appointment.</p>
      </div>

      <form className="form-card" onSubmit={handleSubmit}>
        {message && <div className="success-message">{message}</div>}
        {error && <div className="error-message">{error}</div>}

        <div className="form-grid">
          <label>
            Full name
            <input name="patient_name" value={form.patient_name}
              onChange={handleChange} required />
          </label>

          <label>
            Email address
            <input name="patient_email" type="email"
              value={form.patient_email} onChange={handleChange} required />
          </label>

          <label>
            Phone number
            <input name="patient_phone" type="tel"
              value={form.patient_phone} onChange={handleChange} required />
          </label>

          <label>
            Service
            <select name="service" value={form.service}
              onChange={handleChange} required disabled={loading}>
              <option value="">Select a service</option>
              {services.map((service) => (
                <option key={service.id} value={service.id}>
                  {service.name}
                </option>
              ))}
            </select>
          </label>

          <label>
            Appointment date
            <input name="appointment_date" type="date"
              min={new Date().toLocaleDateString('en-CA')}
              value={form.appointment_date} onChange={handleChange} required />
          </label>

          <label>
            Appointment time
            <input name="appointment_time" type="time"
              value={form.appointment_time} onChange={handleChange} required />
          </label>
        </div>

        <label>
          Reason for appointment
          <textarea name="reason" rows="4"
            value={form.reason} onChange={handleChange} required />
        </label>

        <button className="btn btn-primary form-submit"
          disabled={submitting || loading}>
          {submitting ? 'Submitting...' : 'Submit Appointment Request'}
        </button>

        <p className="form-note">
          Your request will be reviewed by clinic staff.
          Submission does not guarantee appointment confirmation.
        </p>
      </form>
    </main>
  );
}

export default BookAppointment;
