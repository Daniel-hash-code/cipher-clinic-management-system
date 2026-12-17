import { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import api from '../../services/api';

function BookAppointment() {
  const [searchParams] = useSearchParams();

  const [clinics, setClinics] = useState([]);
  const [clinicLoading, setClinicLoading] = useState(true);
  const [services, setServices] = useState([]);
  const [serviceLoading, setServiceLoading] = useState(
    Boolean(searchParams.get('clinic'))
  );
  const [submitting, setSubmitting] = useState(false);
  const [paymentLoading, setPaymentLoading] = useState(false);

  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  const [appointment, setAppointment] = useState(null);
  const [paymentMethod, setPaymentMethod] = useState('MPESA');
  const [paymentPhone, setPaymentPhone] = useState('');
  const [paymentPublicId, setPaymentPublicId] = useState('');
  const [paymentStatus, setPaymentStatus] = useState('');
  const [paymentMessage, setPaymentMessage] = useState('');

  const [form, setForm] = useState({
    clinic: searchParams.get('clinic') || '',
    patient_name: '',
    patient_email: '',
    patient_phone: '',
    service: searchParams.get('service') || '',
    appointment_date: '',
    appointment_time: '',
    reason: '',
  });

  const selectedService = services.find(
    (service) => String(service.id) === String(form.service)
  );

  useEffect(() => {
    api.get('organizations/clinics/')
      .then((response) => {
        const data = response.data;
        setClinics(Array.isArray(data) ? data : data.results || []);
      })
      .catch(() => setError('Unable to load available clinics.'))
      .finally(() => setClinicLoading(false));
  }, []);

  useEffect(() => {
    if (!form.clinic) {
      return undefined;
    }

    let active = true;

    api.get('services/', { params: { clinic: form.clinic } })
      .then((response) => {
        if (!active) return;
        const data = response.data;
        setServices(Array.isArray(data) ? data : data.results || []);
      })
      .catch(() => {
        if (active) setError('Unable to load services for this clinic.');
      })
      .finally(() => {
        if (active) setServiceLoading(false);
      });

    return () => {
      active = false;
    };
  }, [form.clinic]);

  // Check M-Pesa payment status after an STK Push is initiated.
  useEffect(() => {
    if (!paymentPublicId || paymentStatus === 'SUCCESS' ||
        paymentStatus === 'FAILED') {
      return undefined;
    }

    let attempts = 0;
    let active = true;

    const checkPayment = async () => {
      if (!active) return;

      attempts += 1;

      try {
        const response = await api.get(
          `payments/${paymentPublicId}/`
        );

        if (!active) return;

        const status = response.data.status;
        setPaymentStatus(status);

        if (status === 'SUCCESS') {
          setPaymentMessage(
            `Payment received successfully. Receipt: ${
              response.data.receipt_number || 'Confirmed'
            }`
          );
        } else if (status === 'FAILED') {
          setPaymentMessage(
            response.data.result_description ||
            'Payment was not successful. You can try again.'
          );
        } else {
          setPaymentMessage(
            'Waiting for M-Pesa confirmation. Please complete the prompt on your phone.'
          );
        }
      } catch {
        if (active) {
          setPaymentMessage(
            'Unable to retrieve payment status. Please try again shortly.'
          );
        }
      }

      if (attempts >= 40 && active) {
        clearInterval(timer);
        setPaymentMessage(
          'We have not received confirmation yet. Check your M-Pesa messages before attempting another payment.'
        );
      }
    };

    const timer = setInterval(checkPayment, 3000);
    checkPayment();

    return () => {
      active = false;
      clearInterval(timer);
    };
  }, [paymentPublicId, paymentStatus]);

  const handleChange = (event) => {
    const { name, value } = event.target;

    if (name === 'clinic') {
      setServices([]);
      setServiceLoading(Boolean(value));
      setError('');
    }

    setForm((previous) => ({
      ...previous,
      [name]: value,
      ...(name === 'clinic' ? { service: '' } : {}),
    }));
  };

  const handleSubmit = async (event) => {
    event.preventDefault();

    setError('');
    setMessage('');
    setSubmitting(true);

    try {
      const response = await api.post('appointments/', {
        ...form,
        clinic: Number(form.clinic),
        service: Number(form.service),
      });

      setAppointment(response.data);
      setPaymentPhone(form.patient_phone);
      setMessage(
        'Your appointment request has been submitted. You can now proceed to payment.'
      );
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

  const handleMpesaPayment = async () => {
    if (!appointment?.id) {
      setError('Appointment information is missing. Please submit your appointment again.');
      return;
    }

    if (!paymentPhone.trim()) {
      setError('Enter the M-Pesa phone number.');
      return;
    }

    setError('');
    setPaymentMessage('');
    setPaymentStatus('');
    setPaymentPublicId('');
    setPaymentLoading(true);

    try {
      const response = await api.post('payments/mpesa/stk-push/', {
        appointment_id: appointment.id,
        phone_number: paymentPhone,
      });

      setPaymentPublicId(response.data.payment_id);
      setPaymentStatus(response.data.status || 'PENDING');
      setPaymentMessage(
        response.data.message ||
        'M-Pesa payment request sent. Check your phone and enter your M-Pesa PIN.'
      );
    } catch (err) {
      const data = err.response?.data;

      setError(
        data
          ? JSON.stringify(data)
          : 'Unable to initiate M-Pesa payment. Please try again.'
      );
    } finally {
      setPaymentLoading(false);
    }
  };

  const resetBooking = () => {
    setServices([]);
    setServiceLoading(false);
    setAppointment(null);
    setPaymentPublicId('');
    setPaymentStatus('');
    setPaymentMessage('');
    setMessage('');
    setError('');

    setForm({
      clinic: '',
      patient_name: '',
      patient_email: '',
      patient_phone: '',
      service: '',
      appointment_date: '',
      appointment_time: '',
      reason: '',
    });
  };

  return (
    <main className="content-page">
      <div className="content-heading">
        <span className="eyebrow">ONLINE BOOKING</span>
        <h1>Request an Appointment</h1>
        <p>
          Complete the form to request a clinic appointment.
        </p>
      </div>

      {message && (
        <div className="success-message">{message}</div>
      )}

      {error && (
        <div className="error-message">{error}</div>
      )}

      {!appointment ? (
        <form className="form-card" onSubmit={handleSubmit}>
          <div className="form-grid">
            <label>
              Clinic
              <select
                name="clinic"
                value={form.clinic}
                onChange={handleChange}
                required
                disabled={clinicLoading}
              >
                <option value="">
                  {clinicLoading ? 'Loading clinics...' : 'Select a clinic'}
                </option>
                {clinics.map((clinic) => (
                  <option key={clinic.id} value={clinic.id}>
                    {clinic.name}
                  </option>
                ))}
              </select>
            </label>

            <label>
              Full name
              <input
                name="patient_name"
                value={form.patient_name}
                onChange={handleChange}
                required
              />
            </label>

            <label>
              Email address
              <input
                name="patient_email"
                type="email"
                value={form.patient_email}
                onChange={handleChange}
                required
              />
            </label>

            <label>
              Phone number
              <input
                name="patient_phone"
                type="tel"
                value={form.patient_phone}
                onChange={handleChange}
                placeholder="0712345678"
                required
              />
            </label>

            <label>
              Service
              <select
                name="service"
                value={form.service}
                onChange={handleChange}
                required
                disabled={!form.clinic || serviceLoading}
              >
                <option value="">
                  {serviceLoading
                    ? 'Loading services...'
                    : form.clinic
                      ? 'Select a service'
                      : 'Select a clinic first'}
                </option>
                {services.map((service) => (
                  <option key={service.id} value={service.id}>
                    {service.name}
                  </option>
                ))}
              </select>
            </label>

            <label>
              Appointment date
              <input
                name="appointment_date"
                type="date"
                min={new Date().toLocaleDateString('en-CA')}
                value={form.appointment_date}
                onChange={handleChange}
                required
              />
            </label>

            <label>
              Appointment time
              <input
                name="appointment_time"
                type="time"
                value={form.appointment_time}
                onChange={handleChange}
                required
              />
            </label>
          </div>

          {selectedService && (
            <div className="payment-summary">
              <strong>Selected service</strong>
              <p>{selectedService.name}</p>
              <strong>
                KSh {Number(selectedService.price).toLocaleString('en-KE')}
              </strong>
            </div>
          )}

          <label>
            Reason for appointment
            <textarea
              name="reason"
              rows="4"
              value={form.reason}
              onChange={handleChange}
              required
            />
          </label>

          <button
            className="btn btn-primary form-submit"
            disabled={submitting || clinicLoading || serviceLoading}
          >
            {submitting ? 'Submitting...' : 'Submit Appointment Request'}
          </button>

          <p className="form-note">
            Your request will be reviewed by clinic staff.
            Submission does not guarantee appointment confirmation.
          </p>
        </form>
      ) : (
        <section className="form-card payment-card">
          <h2>Appointment Request Submitted</h2>

          <p>
            Appointment reference: <strong>#{appointment.id}</strong>
          </p>

          <div className="payment-summary">
            <strong>{selectedService?.name || 'Clinic service'}</strong>
            <p>
              Amount due
            </p>
            <strong>
              KSh {Number(
                selectedService?.price || 0
              ).toLocaleString('en-KE')}
            </strong>
          </div>

          <h3>Choose a payment method</h3>

          <label className="payment-option">
            <input
              type="radio"
              name="payment_method"
              value="MPESA"
              checked={paymentMethod === 'MPESA'}
              onChange={() => setPaymentMethod('MPESA')}
            />
            <span>
              <strong>M-Pesa</strong>
              <small>Receive a payment prompt on your phone.</small>
            </span>
          </label>

          <label className="payment-option payment-option-disabled">
            <input
              type="radio"
              name="payment_method"
              value="CARD"
              checked={paymentMethod === 'CARD'}
              onChange={() => setPaymentMethod('CARD')}
              disabled
            />
            <span>
              <strong>Debit / Credit Card</strong>
              <small>Card gateway integration is being configured.</small>
            </span>
          </label>

          {paymentMethod === 'MPESA' && (
            <>
              <label>
                M-Pesa phone number
                <input
                  type="tel"
                  value={paymentPhone}
                  onChange={(event) => setPaymentPhone(event.target.value)}
                  placeholder="0712345678"
                  required
                />
              </label>

              <button
                type="button"
                className="btn btn-primary form-submit"
                onClick={handleMpesaPayment}
                disabled={paymentLoading || paymentStatus === 'SUCCESS'}
              >
                {paymentLoading
                  ? 'Sending payment request...'
                  : 'Pay with M-Pesa'}
              </button>
            </>
          )}

          {paymentMessage && (
            <div className={
              paymentStatus === 'SUCCESS'
                ? 'success-message'
                : paymentStatus === 'FAILED'
                  ? 'error-message'
                  : 'form-note'
            }>
              {paymentMessage}
            </div>
          )}

          {paymentPublicId && (
            <p className="form-note">
              Payment reference: {paymentPublicId}
            </p>
          )}

          <button
            type="button"
            className="btn btn-secondary"
            onClick={resetBooking}
          >
            Make Another Appointment
          </button>
        </section>
      )}
    </main>
  );
}

export default BookAppointment;