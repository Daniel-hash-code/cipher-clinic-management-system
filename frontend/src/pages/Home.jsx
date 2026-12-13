import { Link } from 'react-router-dom';

function ServiceCard({ icon, title, description }) {
  return (
    <article className="service-card">
      <div className="service-icon">{icon}</div>
      <h3>{title}</h3>
      <p>{description}</p>
      <Link to="/services">Explore services →</Link>
    </article>
  );
}

function Home() {
  return (
    <>
      <section className="hero">
        <div className="hero-container">
          <div className="hero-content">
            <span className="eyebrow">YOUR HEALTH, OUR PRIORITY</span>
            <h1>Better Healthcare.<span> Simpler Access.</span></h1>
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
              <div><strong>Accessible</strong><span>Convenient booking</span></div>
              <div><strong>Connected</strong><span>Digital healthcare</span></div>
              <div><strong>Patient-first</strong><span>Care that matters</span></div>
            </div>
          </div>

          <div className="hero-visual">
            <div className="hero-circle">
              <div className="medical-cross">+</div>
              <div className="floating-card card-top">
                <span className="floating-icon">♥</span>
                <div><strong>Your health matters</strong><small>Care starts here</small></div>
              </div>
              <div className="floating-card card-bottom">
                <span className="floating-icon">✓</span>
                <div><strong>Easy appointments</strong><small>Book at your convenience</small></div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <section className="stats-section">
        <div className="stats-container">
          <div><strong>01</strong><span>Discover services</span></div>
          <div><strong>02</strong><span>Book appointments</span></div>
          <div><strong>03</strong><span>Manage your visits</span></div>
          <div><strong>04</strong><span>Stay informed</span></div>
        </div>
      </section>

      <section className="section services-section">
        <div className="section-heading">
          <span className="eyebrow">WHAT WE OFFER</span>
          <h2>Healthcare services made simpler</h2>
          <p>Explore our service categories and take the next step towards managing your health.</p>
        </div>

        <div className="service-grid">
          <ServiceCard icon="✚" title="General Consultation"
            description="Access professional consultations for your general healthcare needs." />
          <ServiceCard icon="♡" title="Preventive Care"
            description="Prioritise your wellbeing through preventive healthcare services." />
          <ServiceCard icon="⌕" title="Health Assessment"
            description="Arrange assessments and discuss your healthcare concerns." />
        </div>

        <div className="section-action">
          <Link to="/services" className="btn btn-outline">View All Services →</Link>
        </div>
      </section>

      <section className="booking-banner">
        <div>
          <span className="eyebrow">GET STARTED TODAY</span>
          <h2>Your health journey starts with one appointment.</h2>
          <p>Explore available services and request an appointment online.</p>
        </div>
        <Link to="/appointments/book" className="btn btn-white">Book Your Visit →</Link>
      </section>
    </>
  );
}

export default Home;
