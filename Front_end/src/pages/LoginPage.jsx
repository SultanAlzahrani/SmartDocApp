import { useEffect } from "react";
import { useNavigate } from "react-router-dom";

const LoginPage = ({ user }) => {
  const navigate = useNavigate();

  useEffect(() => {
    if (user) {
      navigate("/dashboard");
    }
  }, [user]);

  const handleLogin = () => {
    window.location.href = "http://localhost:8000/auth/login";
  };

  return (
    <div className="login-container">
      <div className="login-box">
        <img src="/assets/logo1.png" alt="SmartDocApp" className="login-logo" />
        <h1>Welcome to SmartDocApp</h1>
        <p>Securely scan, classify, and store your documents</p>
        <button className="google-btn" onClick={handleLogin}>
          <img src="/assets/google.webp" alt="Google" />
          Sign in with Google
        </button>
      </div>
    </div>
  );
};

export default LoginPage;
