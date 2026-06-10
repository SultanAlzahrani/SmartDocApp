import { Link, useNavigate } from "react-router-dom";
import "../styles/navbar.css";

const Navbar = ({ user }) => {
  const navigate = useNavigate();

  const logout = () => {
    window.location.href = "http://localhost:8000/auth/logout";
  };

  return (
    <nav className="navbar">
      <div className="logo-area">
        <img src="/assets/logoT2.png" alt="SmartDocApp" className="logo" />
      </div>

      <ul className="nav-links">
        <li>
          <Link to="/dashboard">Dashboard</Link>
        </li>
        <li>
          <Link to="/upload">Upload</Link>
        </li>
        <li>
          <Link to="/files">Files</Link>
        </li>

        <li>
          <Link to="/config">Config</Link> {/* ✅ NEW */}
        </li>
        <li>
          <Link to="/documentation">Documentation</Link>
        </li>
        {user && (
          <div className="user-area">
            <li className="user-info">
              <img
                src={"/assets/user.png"}
                alt="User"
                className="user-avatar"
              />
              <span>{user.name || user.email}</span>
            </li>
            <li>
              <button onClick={logout} className="logout-btn">
                Logout
              </button>
            </li>
          </div>
        )}
      </ul>
    </nav>
  );
};

export default Navbar;
