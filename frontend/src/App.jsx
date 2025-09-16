import { useState } from "react";
import { Routes, Route, Navigate, useLocation } from "react-router-dom"; 
import Navbar from "./components/Navbar";
import LandingPage from "./pages/LandingPage";
import DashboardPage from "./pages/DashboardPage";

// This helper function ensures we only consider a real token as valid
const getInitialToken = () => {
  const token = localStorage.getItem("authToken");
  // Return the token only if it's a non-empty string.
  // This prevents issues with empty strings or the string "undefined".
  return token && token !== "undefined" ? token : null;
};

function App() {
  // Use the helper function for the initial state
  const [token, setToken] = useState(getInitialToken());
  
  const [authOpen, setAuthOpen] = useState(false);
  const location = useLocation();
  const showNavbar = location.pathname !== '/dashboard';

  const handleLoginSuccess = (newToken) => {
    localStorage.setItem("authToken", newToken);
    setToken(newToken);
    setAuthOpen(false);
  };

  const handleLogout = () => {
    localStorage.removeItem("authToken");
    setToken(null);
  };

  // ... the rest of your App.jsx component remains the same ...
  // (return statement with <Routes>, etc.)
  return (
    <div className="App">
      {showNavbar && (
        <Navbar 
          user={token} 
          onLogout={handleLogout} 
          setAuthOpen={setAuthOpen}
        />
      )}
      <Routes>
        <Route 
          path="/" 
          element={
            !token ? (
              <LandingPage 
                authOpen={authOpen} 
                setAuthOpen={setAuthOpen}
                onLoginSuccess={handleLoginSuccess}
              />
            ) : (
              <Navigate to="/dashboard" />
            )
          } 
        />
        <Route 
          path="/dashboard"
          element={
            token ? (
              <DashboardPage onLogout={handleLogout} />
            ) : (
              <Navigate to="/" />
            )
          }
        />
      </Routes>
    </div>
  );
}

export default App;