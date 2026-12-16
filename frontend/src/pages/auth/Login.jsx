import { useState } from 'react';
import { Link, useNavigate, useLocation } from 'react-router-dom';
import { login } from '../../services/authService';

function Login() {
  const navigate = useNavigate();
  const location = useLocation();
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError('');
    setLoading(true);

    try {
      await login(username, password);
      navigate('/clinics');
    } catch {
      setError('Login failed. Check your username and password.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="content-page">
      <div className="content-heading">
        <span className="eyebrow">SECURE ACCESS</span>
        <h1>Welcome Back</h1>
        <p>Sign in using your clinic account credentials.</p>
      </div>

      <form className="form-card auth-card" onSubmit={handleSubmit}>
        {location.state?.message && (
          <div className="success-message">{location.state.message}</div>
        )}
        {error && <div className="error-message">{error}</div>}

        <label>
          Username
          <input value={username} onChange={(e) => setUsername(e.target.value)}
            autoComplete="username" required />
        </label>

        <label>
          Password
          <input type="password" value={password}
            onChange={(e) => setPassword(e.target.value)}
            autoComplete="current-password" required />
        </label>

        <button className="btn btn-primary form-submit" disabled={loading}>
          {loading ? 'Signing in...' : 'Sign In'}
        </button>

        <p className="form-note">
          Don't have an account? <Link to="/register">Create one</Link>
        </p>
        <Link to="/">Return to homepage</Link>
      </form>
    </main>
  );
}

export default Login;
