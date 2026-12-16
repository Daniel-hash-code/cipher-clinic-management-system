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
import ClinicSelection from './pages/clinics/ClinicSelection';
import ClinicWorkspace from './pages/clinics/ClinicWorkspace';
import Register from './pages/auth/Register';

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
        <Route path="/register" element={<Register />} />
        <Route path="/services" element={<Services />} />
        <Route path="/appointments/book" element={<BookAppointment />} />
        <Route path="/staff/dashboard" element={<StaffDashboard />} />
        <Route path="/staff/appointments" element={<StaffAppointments />} />
         <Route path="/clinics" element={<ClinicSelection />} />
        <Route path="/clinics/:clinicSlug" element={<ClinicWorkspace />} />
        <Route path="*" element={<NotFound />} />
      </Routes>
      <Footer />
    </div>
  );
}

export default App;
