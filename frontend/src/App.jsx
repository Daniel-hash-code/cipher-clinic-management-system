import { Routes, Route } from 'react-router-dom';
import Navbar from './components/navigation/Navbar';
import Footer from './components/navigation/Footer';
import Home from './pages/Home';
import Login from './pages/auth/Login';
import Services from './pages/patient/Services';
import BookAppointment from './pages/patient/BookAppointment';
import StaffDashboard from './pages/staff/StaffDashboard';
import StaffAppointments from './pages/staff/StaffAppointments';
import './App.css';

function NotFound() {
  return (
    <main className="placeholder-page">
      <h1>404 - Page Not Found</h1>
      <p>The page you requested could not be found.</p>
      <a href="/">Return Home</a>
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
        <Route path="/register" element={
          <main className="placeholder-page">
            <h1>Patient Registration</h1>
            <p>Patient registration is not yet available.</p>
          </main>
        } />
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
