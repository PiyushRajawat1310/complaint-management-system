// frontend/src/pages/AdminPanel.js
import React, { useEffect, useState } from "react";
import API from "../services/api";

export default function AdminPanel() {
  const [complaints, setComplaints] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [staffList, setStaffList] = useState([]);
  const [selectedComplaint, setSelectedComplaint] = useState(null);

  useEffect(() => {
    loadComplaints();
    loadStaff();
  }, []);

  const loadComplaints = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await API.get("/complaints/");
      setComplaints(res.data);
    } catch (err) {
      setError(err.response?.data || err.message);
    } finally {
      setLoading(false);
    }
  };

  const loadStaff = async () => {
    try {
      const res = await API.get("/staff/");
      console.log("Staff list loaded:", res.data);
      setStaffList(res.data);
    } catch (err) {
      console.error("Failed to load staff:", err);
    }
  };

  const updateStatus = async (id, status) => {
    try {
      await API.patch(`/complaints/${id}/`, { status });
      setComplaints((prev) => prev.map(p => (p.id === id ? { ...p, status } : p)));
    } catch (err) {
      alert("Update failed: " + (err.response?.data || err.message));
    }
  };

  const assignStaff = async (complaintId, staffId) => {
    if (!staffId) {
      alert("Please select a staff member");
      return;
    }
    try {
      await API.patch(`/complaints/${complaintId}/`, { staff: staffId });
      alert("Staff assigned successfully!");
      await loadComplaints();
      setSelectedComplaint(null);
    } catch (err) {
      const errorMsg = JSON.stringify(err.response?.data) || err.message;
      console.error("Assign error:", err.response?.data);
      alert("Assign failed: " + errorMsg);
    }
  };

  const removeComplaint = async (id) => {
    if (!window.confirm("Delete complaint? This is permanent.")) return;
    try {
      await API.delete(`/complaints/${id}/`);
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
          {/* Optional quick filter for 'Assigned to me' */}
          <div className="list-group-item bg-light">
            <button className="btn btn-sm btn-outline-secondary me-2" onClick={() => loadComplaints()}>All</button>
            <button className="btn btn-sm btn-outline-primary" onClick={async ()=>{
              await loadComplaints();
              const me = JSON.parse(localStorage.getItem('user')||'null')?.username;
              setComplaints(prev => prev.filter(c => c.staff === me));
            }}>Assigned to me</button>
          </div>
          {complaints.map(c => (
            <div key={c.id} className={`list-group-item ${c.status === 'pending_approval' ? 'border-warning bg-warning bg-opacity-10' : ''}`}>
              <div className="d-flex justify-content-between">
                <div>
                  <b>{c.title}</b> <small className="text-muted">#{c.id}</small>
                  <div className="small">{c.description}</div>
                  <div className="small">Category: {c.ai_category || (c.category && c.category.name) || "—"}</div>
                </div>

                <div style={{ minWidth: 220 }}>
                  {c.status === "resolved" ? (
                    <>
                      <div className="mb-2">
                        <span className="badge bg-success w-100 p-2">✓ RESOLVED</span>
                      </div>
                      <div className="mb-2">
                        <button className="btn btn-sm btn-danger w-100" onClick={()=>removeComplaint(c.id)}>Delete</button>
                      </div>
                    </>
                  ) : (
                    <>
                      <div className="mb-2">
                        <select className="form-select form-select-sm" value={c.status} onChange={(e)=>updateStatus(c.id, e.target.value)}>
                          <option value="pending">Pending</option>
                          <option value="in_progress">In Progress</option>
                          <option value="pending_approval">Pending Approval</option>
                          <option value="resolved">Resolved</option>
                        </select>
                      </div>

                      <div className="mb-2">
                        {c.status === "pending_approval" ? (
                          <button className="btn btn-sm btn-success me-2" onClick={()=>updateStatus(c.id,"resolved")}>
                            ✓ Approve & Resolve
                          </button>
                        ) : (
                          <>
                            <button className="btn btn-sm btn-outline-primary me-2" onClick={()=>updateStatus(c.id,"in_progress")}>In Progress</button>
                            <button className="btn btn-sm btn-success me-2" onClick={()=>updateStatus(c.id,"resolved")}>Resolve</button>
                          </>
                        )}
                        <button className="btn btn-sm btn-danger" onClick={()=>removeComplaint(c.id)}>Delete</button>
                      </div>
                    </>
                  )}

                  <div>
                    <label className="form-label small">Assign to Staff:</label>
                    <select
                      className="form-select form-select-sm mb-1"
                      value={c._selectedStaff || ""}
                      onChange={(e) => {
                        const staffUsername = e.target.value;
                        setComplaints(prev => prev.map(p => 
                          p.id === c.id ? { ...p, _selectedStaff: staffUsername } : p
                        ));
                      }}
                    >
                      <option value="">Select staff member...</option>
                      {staffList.map(staff => (
                        <option key={staff.id} value={staff.username}>
                          {staff.full_name} {staff.department ? `(${staff.department})` : ''}
                        </option>
                      ))}
                    </select>
                    <button 
                      className="btn btn-sm btn-primary w-100" 
                      onClick={() => assignStaff(c.id, c._selectedStaff)}
                      disabled={!c._selectedStaff}
                    >
                      Assign Staff
                    </button>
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

