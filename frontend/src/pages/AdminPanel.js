// frontend/src/pages/AdminPanel.js
import React, { useEffect, useState } from "react";
import API from "../services/api";

export default function AdminPanel() {
  const [complaints, setComplaints] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [selected, setSelected] = useState(null); // selected complaint for assign

  useEffect(() => {
    loadComplaints();
  }, []);

  const loadComplaints = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await API.get("/complaints/complaints/");
      setComplaints(res.data);
    } catch (err) {
      setError(err.response?.data || err.message);
    } finally {
      setLoading(false);
    }
  };

  const updateStatus = async (id, status) => {
    try {
      await API.patch(`/complaints/complaints/${id}/`, { status });
      setComplaints((prev) => prev.map(p => (p.id === id ? { ...p, status } : p)));
    } catch (err) {
      alert("Update failed: " + (err.response?.data || err.message));
    }
  };

  const assignStaff = async (id, staffUsername) => {
    try {
      // backend expects staff field as user id or username depending on serializer; using username here
      await API.patch(`/complaints/complaints/${id}/`, { staff: staffUsername });
      await loadComplaints();
      setSelected(null);
    } catch (err) {
      alert("Assign failed: " + (err.response?.data || err.message));
    }
  };

  const removeComplaint = async (id) => {
    if (!window.confirm("Delete complaint? This is permanent.")) return;
    try {
      await API.delete(`/complaints/complaints/${id}/`);
      setComplaints((prev) => prev.filter(p => p.id !== id));
    } catch (err) {
      alert("Delete failed: " + (err.response?.data || err.message));
    }
  };

  // Logout helper (you asked where to put logout — easy: place this in a Navbar or here)
  const logout = () => {
    localStorage.clear();
    window.location.href = "/login";
  };

  if (loading) return <div className="container mt-4">Loading...</div>;
  if (error) return <div className="container mt-4 text-danger">Error: {JSON.stringify(error)}</div>;

  return (
    <div className="container mt-4">
      <div className="d-flex justify-content-between align-items-center mb-3">
        <h3>Admin Panel — Complaints</h3>
        <div>
          <button className="btn btn-secondary me-2" onClick={loadComplaints}>Refresh</button>
          <button className="btn btn-danger" onClick={logout}>Logout</button>
        </div>
      </div>

      {complaints.length === 0 ? (
        <div>No complaints found.</div>
      ) : (
        <div className="list-group">
          {complaints.map(c => (
            <div key={c.id} className="list-group-item">
              <div className="d-flex justify-content-between">
                <div>
                  <b>{c.title}</b> <small className="text-muted">#{c.id}</small>
                  <div className="small">{c.description}</div>
                  <div className="small">Category: {c.ai_category || (c.category && c.category.name) || "—"}</div>
                </div>

                <div style={{ minWidth: 220 }}>
                  <div className="mb-2">
                    <select className="form-select form-select-sm" value={c.status} onChange={(e)=>updateStatus(c.id, e.target.value)}>
                      <option value="pending">Pending</option>
                      <option value="in_progress">In Progress</option>
                      <option value="resolved">Resolved</option>
                    </select>
                  </div>

                  <div className="mb-2">
                    <button className="btn btn-sm btn-outline-primary me-2" onClick={()=>updateStatus(c.id,"in_progress")}>In Progress</button>
                    <button className="btn btn-sm btn-success me-2" onClick={()=>updateStatus(c.id,"resolved")}>Resolve</button>
                    <button className="btn btn-sm btn-danger" onClick={()=>removeComplaint(c.id)}>Delete</button>
                  </div>

                  <div>
                    <input
                      className="form-control form-control-sm mb-1"
                      placeholder="Assign staff username (optional)"
                      value={selected === c.id ? c._assignVal ?? "" : ""}
                      onChange={(e) => {
                        // temporarily store value on object
                        const val = e.target.value;
                        setComplaints(prev => prev.map(p => p.id === c.id ? { ...p, _assignVal: val } : p));
                        setSelected(c.id);
                      }}
                    />
                    <div className="d-flex">
                      <button className="btn btn-sm btn-outline-secondary me-2" onClick={() => assignStaff(c.id, c._assignVal || null)}>Assign</button>
                      <button className="btn btn-sm btn-outline-secondary" onClick={() => { setComplaints(prev => prev.map(p => p.id === c.id ? { ...p, _assignVal: "" } : p)); setSelected(null); }}>Clear</button>
                    </div>
                  </div>
                </div>
              </div>

              <div className="mt-2 small text-muted">Priority: {c.priority} • Status: {c.status} • Student: {c.student}</div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

