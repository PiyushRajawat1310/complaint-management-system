import React, { useEffect, useState } from "react";
import API from "../services/api";

export default function Dashboard() {
  const [complaints, setComplaints] = useState([]);

  useEffect(() => {
    const load = async () => {
      try {
        const r = await API.get("/complaints/complaints/");
        setComplaints(r.data);
      } catch (err) {
        console.error("Error loading complaints:", err);
      }
    };
    load();
  }, []);

  const handleLogout = () => {
    localStorage.clear();
    window.location.href = "/login";
  };

  return (
    <div className="container mt-4">
      {/* Top bar */}
      <div className="d-flex justify-content-between align-items-center mb-3">
        <h3>Dashboard</h3>
        <button className="btn btn-danger" onClick={handleLogout}>
          Logout
        </button>
      </div>

      {/* Complaints list */}
      <h4>Your Complaints</h4>
      <ul className="list-group">
        {complaints.map((c) => (
          <li className="list-group-item" key={c.id}>
            <b>{c.title}</b> — {c.status} — priority: {c.priority}
            <br />
            category: {c.ai_category || (c.category && c.category.name)}
          </li>
        ))}
      </ul>
    </div>
  );
}

