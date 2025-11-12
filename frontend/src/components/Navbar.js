import React from "react";
import { Link, useNavigate } from "react-router-dom";

export default function Navbar() {
  const navigate = useNavigate();
  const role = localStorage.getItem("role"); // role = "admin" or "student"
  const username = localStorage.getItem("username");

  const handleLogout = () => {
    localStorage.clear();
    navigate("/login");
  };

  const isAdmin = role === "super_admin" || role === "dept_admin";
  
  return (
    <nav className="navbar navbar-expand-lg navbar-dark bg-dark px-3">
      <Link className="navbar-brand" to={isAdmin ? "/admin" : "/dashboard"}>
        Complaint Portal
      </Link>

      <div className="collapse navbar-collapse">
        <ul className="navbar-nav me-auto mb-2 mb-lg-0">
          {role === "student" && (
            <>
              <li className="nav-item">
                <Link className="nav-link" to="/dashboard">My Complaints</Link>
              </li>
              <li className="nav-item">
                <Link className="nav-link" to="/complaint">Submit Complaint</Link>
              </li>
            </>
          )}
          {isAdmin && (
            <>
              <li className="nav-item">
                <Link className="nav-link" to="/admin">
                  {role === "dept_admin" ? "Department Panel" : "Admin Panel"}
                </Link>
              </li>
              {role === "super_admin" && (
                <li className="nav-item">
                  <Link className="nav-link" to="/analytics">Analytics</Link>
                </li>
              )}
              <li className="nav-item">
                <Link className="nav-link" to="/staff-panel">Staff Panel</Link>
              </li>
            </>
          )}
        </ul>

        <div className="d-flex align-items-center text-light">
          {username && <span className="me-3">Hello, {username}</span>}
          <button className="btn btn-outline-danger btn-sm" onClick={handleLogout}>
            Logout
          </button>
        </div>
      </div>
    </nav>
  );
}

