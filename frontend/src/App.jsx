import { Routes, Route, Link } from 'react-router-dom';
import Navbar from './components/navigation/Navbar';
import Footer from './components/navigation/Footer';
import './App.css';

function Home() {
  return (
    <>
      <section className="hero">
        <div className="hero-container">
          <div className="hero-content">
            <span className="eyebrow">
              YOUR HEALTH, OUR PRIORITY
            </span>

            <h1>
              Better Healthcare.
              <span> Simpler Access.</span>
            </h1>

            <p>
              Take control of your healthcare journey with CipherCare.
              Discover medical services, book appointments and enjoy
              a more convenient healthcare experience.
            </p>

            <div className="hero-actions">
              <Link to="/appointments/book" className="btn btn-primary">
                Book an Appointment →
              </Link>
              <Link to="/services" className="btn btn-outline">
                Explore Services
              </Link>
            </div>

            <div className="hero-trust">
              <div>
                <strong>Accessible</strong>
                <span>Convenient booking</span>
              </div>
              <div>
                <strong>Connected</strong>
                <span>Digital healthcare</span>
              </div>
              <div>
                <strong>Patient-first</strong>
                <span>Care that matters</span>
              </div>
            </div>
          </div>

          <div className="hero-visual">
            <div className="hero-circle">
              <div className="medical-cross">+</div>
              <div className="floating-card card-top">
                <span className="floating-icon">♥</span>
                <div>
                  <strong>Your health matters</strong>
                  <small>Care starts here</small>
                </div>
              </div>
              <div className="floating-card card-bottom">
                <span className="floating-icon">✓</span>
                <div>
                  <strong>Easy appointments</strong>
                  <small>Book at your convenience</small>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <section className="stats-section">
        <div className="stats-container">
          <div>
            <strong>01</strong>
            <span>Discover services</span>
          </div>
          <div>
            <strong>02</strong>
            <span>Book appointments</span>
          </div>
          <div>
            <strong>03</strong>
            <span>Manage your visits</span>
          </div>
          <div>
            <strong>04</strong>
            <span>Stay informed</span>
          </div>
        </div>
      </section>

      <section className="section services-section">
        <div className="section-heading">
          <span className="eyebrow">WHAT WE OFFER</span>
          <h2>Healthcare services made simpler</h2>
          <p>
            Explore our service categories and take the next step
            towards managing your health.
          </p>
        </div>

        <div className="service-grid">
          <ServiceCard
            icon="✚"
            title="General Consultation"
            description="Access professional consultations for your general healthcare needs."
          />
          <ServiceCard
            icon="♡"
            title="Preventive Care"
            description="Prioritise your wellbeing through preventive healthcare services."
          />
          <ServiceCard
            icon="⌕"
            title="Health Assessment"
            description="Arrange assessments and discuss your healthcare concerns."
          />
        </div>

        <div className="section-action">
          <Link to="/services" className="btn btn-outline">
            View All Services →
          </Link>
        </div>
      </section>

      <section className="booking-banner">
        <div>
          <span className="eyebrow">GET STARTED TODAY</span>
          <h2>Your health journey starts with one appointment.</h2>
          <p>
            Take the first step. Explore available services and
            request an appointment online.
          </p>
        </div>
        <Link to="/appointments/book" className="btn btn-white">
          Book Your Visit →
        </Link>
      </section>
    </>
  );
}

function ServiceCard({ icon, title, description }) {
  return (
    <article className="service-card">
      <div className="service-icon">{icon}</div>
      <h3>{title}</h3>
      <p>{description}</p>
      <Link to="/services">Learn more →</Link>
    </article>
  );
}

function Login() {
  return (
    <main className="placeholder-page">
      <h1>Welcome Back</h1>
      <p>Sign in to access your CipherCare account.</p>
      <div className="placeholder-panel">
        Authentication interface coming next.
      </div>
    </main>
  );
}

function Register() {
  return (
    <main className="placeholder-page">
      <h1>Create Your Account</h1>
      <p>Register to access patient services.</p>
      <div className="placeholder-panel">
        Patient registration interface coming next.
      </div>
    </main>
  );
}

function Services() {
  return (
    <main className="placeholder-page">
      <h1>Our Healthcare Services</h1>
      <p>Discover available healthcare services.</p>
      <div className="placeholder-panel">
        Services will be loaded from the Django backend.
      </div>
    </main>
  );
}

function BookAppointment() {
  return (
    <main className="placeholder-page">
      <h1>Book an Appointment</h1>
      <p>Request an appointment at your convenience.</p>
      <div className="placeholder-panel">
        Appointment booking form coming next.
      </div>
    </main>
  );
}

function StaffDashboard() {
  return (
    <main className="placeholder-page">
      <h1>Staff Dashboard</h1>
      <p>Clinic performance and appointment overview.</p>
      <div className="placeholder-panel">
        Staff dashboard coming next.
      </div>
    </main>
  );
}

function StaffAppointments() {
  return (
    <main className="placeholder-page">
      <h1>Appointment Management</h1>
      <p>Review and manage patient appointment requests.</p>
      <div className="placeholder-panel">
        Appointment management coming next.
      </div>
    </main>
  );
}

function NotFound() {
  return (
    <main className="placeholder-page">
      <h1>404 - Page Not Found</h1>
      <Link to="/">Return Home</Link>
    </main>
  );
}

function App() {
  return (
    <div className="app">
      <Navbar />

      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route path="/services" element={<Services />} />
        <Route path="/appointments/book" element={<BookAppointment />} />
        <Route path="/staff/dashboard" element={<StaffDashboard />} />
        <Route path="/staff/appointments" element={<StaffAppointments />} />
        <Route path="*" element={<NotFound />} />
      </Routes>

      <Footer />
    </div>
  );
}

export default App;
