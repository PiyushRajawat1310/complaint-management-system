import React, { useEffect, useState } from "react";
import API from "../services/api";

export default function Dashboard() {
  const [complaints, setComplaints] = useState([]);

  const loadComplaints = async () => {
    try {
      const r = await API.get("/complaints/");
      setComplaints(r.data);
    } catch (err) {
      console.error("Error loading complaints:", err);
    }
  };

  useEffect(() => {
    loadComplaints();
  }, []);

  const handleDelete = async (id) => {
    if (!window.confirm("Are you sure you want to delete this complaint? This action cannot be undone.")) {
      return;
    }
    
    try {
      await API.delete(`/complaints/${id}/`);
      alert("Complaint deleted successfully");
      // Remove from local state
      setComplaints(complaints.filter(c => c.id !== id));
    } catch (err) {
      alert("Failed to delete complaint: " + (err.response?.data?.detail || err.message));
      console.error("Error deleting complaint:", err);
    }
  };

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
      <div className="d-flex justify-content-between align-items-center mb-3">
        <h4>Your Complaints</h4>
        <button className="btn btn-secondary btn-sm" onClick={loadComplaints}>
          Refresh
        </button>
      </div>
      
      {complaints.length === 0 ? (
        <div className="alert alert-info">No complaints found. Submit your first complaint!</div>
      ) : (
        <div className="list-group">
          {complaints.map((c) => (
            <div className="list-group-item" key={c.id}>
              <div className="d-flex justify-content-between align-items-start">
                <div className="flex-grow-1">
                  <h5 className="mb-1">{c.title}</h5>
                  <p className="mb-1 small">{c.description}</p>
                  <div className="d-flex gap-2 flex-wrap">
                    <span className="badge bg-primary">{c.status}</span>
                  </div>
                  <small className="text-muted d-block mt-2">
                    Submitted: {new Date(c.created_at).toLocaleDateString()}
                  </small>
                </div>
                <div className="ms-3">
                  <button 
                    className="btn btn-danger btn-sm" 
                    onClick={() => handleDelete(c.id)}
                    title="Delete complaint"
                  >
                    Delete
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

