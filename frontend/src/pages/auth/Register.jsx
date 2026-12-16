import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import api from '../../services/api';


function Register() {
  const navigate = useNavigate();

  const [form, setForm] = useState({
    username: '',
    first_name: '',
    last_name: '',
    email: '',
    password: '',
    confirm_password: '',
  });

  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleChange = (event) => {
    setForm({
      ...form,
      [event.target.name]: event.target.value,
    });
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError('');

    if (form.password !== form.confirm_password) {
      setError('Passwords do not match.');
      return;
    }

    setLoading(true);

    try {
      await api.post('register/', {
        username: form.username,
        first_name: form.first_name,
        last_name: form.last_name,
        email: form.email,
        password: form.password,
      });

      navigate('/login', {
        state: { message: 'Registration successful. Please sign in.' },
      });
    } catch (err) {
      const data = err.response?.data;
      const messages = data
        ? Object.entries(data).flatMap(([field, errors]) =>
            (Array.isArray(errors) ? errors : [errors]).map(
              (message) => `${field}: ${message}`
            )
          )
        : ['Registration failed. Please try again.'];

      setError(messages.join(' '));
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="content-page">
      <div className="content-heading">
        <span className="eyebrow">JOIN CIPHERCARE</span>
        <h1>Create Your Account</h1>
        <p>Register to access healthcare services and appointments.</p>
      </div>

      <form className="form-card auth-card" onSubmit={handleSubmit}>
        {error && <div className="error-message">{error}</div>}

        <label>
          Username
          <input
            name="username"
            value={form.username}
            onChange={handleChange}
            autoComplete="username"
            required
          />
        </label>

        <label>
          First Name
          <input
            name="first_name"
            value={form.first_name}
            onChange={handleChange}
            autoComplete="given-name"
            required
          />
        </label>

        <label>
          Last Name
          <input
            name="last_name"
            value={form.last_name}
            onChange={handleChange}
            autoComplete="family-name"
            required
          />
        </label>

        <label>
          Email Address
          <input
            type="email"
            name="email"
            value={form.email}
            onChange={handleChange}
            autoComplete="email"
            required
          />
        </label>

        <label>
          Password
          <input
            type="password"
            name="password"
            value={form.password}
            onChange={handleChange}
            autoComplete="new-password"
            minLength={8}
            required
          />
        </label>

        <label>
          Confirm Password
          <input
            type="password"
            name="confirm_password"
            value={form.confirm_password}
            onChange={handleChange}
            autoComplete="new-password"
            minLength={8}
            required
          />
        </label>

        <button
          className="btn btn-primary form-submit"
          disabled={loading}
        >
          {loading ? 'Creating account...' : 'Create Account'}
        </button>

        <p className="form-note">
          Already have an account? <Link to="/login">Sign in</Link>
        </p>
      </form>
    </main>
  );
}

export default Register;
