import React, { useEffect, useState } from "react";
import API from "../services/api";

export default function StaffPanel() {
  const [complaints, setComplaints] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const user = JSON.parse(localStorage.getItem("user") || "null");

  useEffect(() => { load(); }, []);

  const load = async () => {
    setLoading(true); setError(null);
    try {
      const r = await API.get("/complaints/");
      const uname = user?.username;
      setComplaints(r.data.filter(c => (c.staff === uname)));
    } catch (e) {
      setError(e?.response?.data || e.message);
    } finally { setLoading(false); }
  };

  const addUpdate = async (id, message) => {
    try {
      await API.post(`/complaints/${id}/updates/`, { message });
      await load();
    } catch (e) {
      alert("Failed to add update: " + (e?.response?.data || e.message));
    }
  };

  const updateStatus = async (id, status) => {
    try {
      await API.patch(`/complaints/${id}/`, { status });
      alert(`Status updated to: ${status}`);
      await load();
    } catch (e) {
      alert("Failed to update status: " + JSON.stringify(e?.response?.data || e.message));
    }
  };

  if (loading) return <div className="container mt-4">Loading...</div>;
  if (error) return <div className="container mt-4 text-danger">Error: {JSON.stringify(error)}</div>;

  return (
    <div className="container mt-4">
      <div className="d-flex justify-content-between">
        <h3>My Assigned Complaints</h3>
        <button className="btn btn-secondary" onClick={load}>Refresh</button>
      </div>
      <div className="list-group mt-3">
        {complaints.map(c => (
          <div className="list-group-item" key={c.id}>
            <div className="d-flex justify-content-between align-items-start">
              <div className="flex-grow-1">
                <b>{c.title}</b> <small className="text-muted">#{c.id}</small>
                <div className="small">{c.description}</div>
                <div className="small text-muted">Priority: {c.priority} • Status: {c.status}</div>
              </div>
              <div className="ms-3" style={{ minWidth: 180 }}>
                {c.status === "resolved" ? (
                  <span className="badge bg-success w-100 p-2">✓ RESOLVED (Read-Only)</span>
                ) : (
                  <>
                    {c.status === "pending" && (
                      <button className="btn btn-sm btn-primary mb-1 w-100" onClick={() => updateStatus(c.id, "in_progress")}>
                        Start Working
                      </button>
                    )}
                    {c.status === "in_progress" && (
                      <button className="btn btn-sm btn-success w-100" onClick={() => updateStatus(c.id, "pending_approval")}>
                        Mark as Ready for Review
                      </button>
                    )}
                    {c.status === "pending_approval" && (
                      <span className="badge bg-warning text-dark w-100 p-2">Waiting for Admin Approval</span>
                    )}
                  </>
                )}
              </div>
            </div>

            <Updates complaintId={c.id} onAdd={addUpdate} isResolved={c.status === "resolved"} />
          </div>
        ))}
      </div>
    </div>
  );
}

function Updates({ complaintId, onAdd, isResolved }) {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [msg, setMsg] = useState("");

  useEffect(() => { load(); }, [complaintId]);

  const load = async () => {
    setLoading(true);
    try {
      const r = await API.get(`/complaints/${complaintId}/updates/`);
      setItems(r.data);
    } finally { setLoading(false); }
  };

  return (
    <div className="mt-2">
      {!isResolved && (
        <div className="input-group input-group-sm mb-2">
          <input className="form-control" placeholder="Add progress update" value={msg}
                 onChange={e=>setMsg(e.target.value)} />
          <button className="btn btn-outline-primary" onClick={()=>{ if(msg.trim()) { onAdd(complaintId, msg.trim()); setMsg(""); } }}>Add</button>
        </div>
      )}
      {loading ? <div className="small text-muted">Loading updates...</div> : (
        <ul className="list-group">
          {items.map(u => (
            <li className="list-group-item small" key={u.id}>
              <div className="d-flex justify-content-between">
                <span>{u.message}</span>
                <span className="text-muted">by {u.author}</span>
              </div>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
