import React, { useState } from "react";
import { ai } from "../services/api";

export default function Chatbot() {
  const [open, setOpen] = useState(false);
  const [msgs, setMsgs] = useState([{ role: "bot", text: "Hi! Ask me to 'check status <id>' or 'file complaint'." }]);
  const [input, setInput] = useState("");

  const send = async () => {
    const text = input.trim();
    if (!text) return;
    setMsgs(m => [...m, { role: "user", text }]);
    setInput("");
    try {
      const r = await ai.chatbot(text);
      setMsgs(m => [...m, { role: "bot", text: r.reply }]);
    } catch (e) {
      setMsgs(m => [...m, { role: "bot", text: "Sorry, something went wrong." }]);
    }
  };

  return (
    <>
      <div style={{ position: "fixed", right: 20, bottom: 20, zIndex: 1000 }}>
        <button className="btn btn-primary rounded-circle" style={{ width: 56, height: 56 }} onClick={() => setOpen(o => !o)}>
          💬
        </button>
      </div>

      {open && (
        <div style={{ position: "fixed", right: 20, bottom: 90, width: 320, zIndex: 1000 }}>
          <div className="card">
            <div className="card-header">Smart Assistant</div>
            <div className="card-body" style={{ maxHeight: 300, overflowY: "auto" }}>
              {msgs.map((m, i) => (
                <div key={i} className={m.role === "bot" ? "text-start" : "text-end"}>
                  <span className={"badge " + (m.role === "bot" ? "bg-secondary" : "bg-primary")}>{m.text}</span>
                </div>
              ))}
            </div>
            <div className="card-footer">
              <div className="input-group input-group-sm">
                <input className="form-control" value={input} onChange={e=>setInput(e.target.value)} placeholder="Type a message" onKeyDown={e=>{ if(e.key==='Enter') send(); }} />
                <button className="btn btn-primary" onClick={send}>Send</button>
              </div>
            </div>
          </div>
        </div>
      )}
    </>
  );
}
