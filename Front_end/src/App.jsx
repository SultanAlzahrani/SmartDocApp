// src/App.jsx

import { useEffect, useState } from "react";
import {
  BrowserRouter as Router,
  Routes,
  Route,
  useNavigate,
} from "react-router-dom";
import LoginPage from "./pages/LoginPage";
import DashboardPage from "./pages/DashboardPage";
import UploadPage from "./pages/UploadPage";
import FilesPage from "./pages/FilesPage";
import Navbar from "./components/Navbar";
import PrivateRoute from "./components/PrivateRoute";
import Documentation from "./pages/Documentation";
import Footer from "./components/Footer";
import ConfigPage from "./pages/configPage";
import NotificationWidget from "./components/NotificationWidget";
import "./styles/app.css";
import "./styles/login.css";
import "./styles/dashboard.css";
import "./styles/upload.css";
import "./styles/files.css";
import "./styles/documentation.css";
import "./styles/config.css";

const AppRoutes = () => {
  const [user, setUser] = useState(null);
  const navigate = useNavigate();

  useEffect(() => {
    fetch("http://localhost:8000/auth/me", {
      credentials: "include",
    })
      .then((res) => {
        if (res.status === 401) {
          setUser(null);
          navigate("/");
        } else {
          return res.json();
        }
      })
      .then((data) => {
        if (data) setUser(data);
      })
      .catch(() => {
        setUser(null);
        navigate("/");
      });
  }, []);

  return (
    <>
      <Navbar user={user} />
      <div className="main-app-section">
        <div className="left-side-app">
          <NotificationWidget />
        </div>
        <div className="right-side-app">
          <Routes>
            <Route path="/" element={<LoginPage user={user} />} />

            <Route
              path="/upload"
              element={
                <PrivateRoute user={user}>
                  <UploadPage user={user} />
                </PrivateRoute>
              }
            />
            <Route
              path="/files"
              element={
                <PrivateRoute user={user}>
                  <FilesPage user={user} />
                </PrivateRoute>
              }
            />
            <Route
              path="/dashboard"
              element={
                <PrivateRoute user={user}>
                  <DashboardPage user={user} />
                </PrivateRoute>
              }
            />
            <Route
              path="/documentation"
              element={
                <PrivateRoute user={user}>
                  <Documentation user={user} />
                </PrivateRoute>
              }
            />

            <Route
              path="/config"
              element={
                <PrivateRoute user={user}>
                  <ConfigPage user={user} />
                </PrivateRoute>
              }
            />
          </Routes>
        </div>
      </div>
      <Footer />
    </>
  );
};

const App = () => (
  <Router>
    <AppRoutes />
  </Router>
);

export default App;
