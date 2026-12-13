import { Link } from 'react-router-dom';

function Footer() {
  return (
    <footer className="site-footer">
      <div className="footer-container">
        <div className="footer-brand">
          <Link to="/" className="brand footer-logo">
            <span className="brand-icon">+</span>
            <span>Cipher<span className="brand-highlight">Care</span></span>
          </Link>
          <p>
            Accessible, convenient and patient-centred healthcare
            management for everyone.
          </p>
        </div>

        <div className="footer-links">
          <h4>Quick Links</h4>
          <Link to="/">Home</Link>
          <Link to="/services">Our Services</Link>
          <Link to="/appointments/book">Book Appointment</Link>
          <Link to="/login">Login</Link>
        </div>

        <div className="footer-links">
          <h4>Contact</h4>
          <span>Kenya</span>
          <span>info@ciphercare.co.ke</span>
          <span>+254 700 000 000</span>
        </div>
      </div>

      <div className="footer-bottom">
        <p>© {new Date().getFullYear()} CipherCare. All rights reserved.</p>
        <p>Healthcare, made accessible.</p>
      </div>
    </footer>
  );
}

export default Footer;
