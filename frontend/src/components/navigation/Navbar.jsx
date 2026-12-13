import { Link, NavLink } from 'react-router-dom';
import './Navbar.css';

function Navbar() {
  return (
    <header className="site-header">
      <div className="nav-container">
        <Link to="/" className="brand">
          <span className="brand-icon">+</span>
          <span>Cipher<span className="brand-highlight">Care</span></span>
        </Link>

        <nav className="main-nav">
          <NavLink to="/" end>Home</NavLink>
          <NavLink to="/services">Services</NavLink>
          <NavLink to="/appointments/book">Appointments</NavLink>
        </nav>

        <div className="nav-actions">
          <Link to="/login" className="nav-login">Login</Link>
          <Link to="/appointments/book" className="btn btn-primary nav-cta">
            Book a Visit
          </Link>
        </div>
      </div>
    </header>
  );
}

export default Navbar;
