import React, {useState} from "react";
import API from "../services/api";

export default function ComplaintForm(){
  const [title,setTitle]=useState("");
  const [description,setDescription]=useState("");
  const [category,setCategory]=useState("");

  const submit = async ()=>{
    // if category blank -> ask AI
    let aiCat = category;
    if(!aiCat){
      const r = await API.post("/ai/predict/", { text: description });
      aiCat = r.data.ai_category;
    }
    const payload = { title, description, category: aiCat };
    await API.post("/complaints/complaints/", payload);
    alert("Complaint submitted");
  };

  return (
    <div className="container mt-4">
      <h3>Submit Complaint</h3>
      <input className="form-control my-2" placeholder="Title" value={title} onChange={e=>setTitle(e.target.value)} />
      <textarea className="form-control my-2" placeholder="Description" value={description} onChange={e=>setDescription(e.target.value)} />
      <input className="form-control my-2" placeholder="Category (optional)" value={category} onChange={e=>setCategory(e.target.value)} />
      <button className="btn btn-success" onClick={submit}>Submit</button>
    </div>
  );
}

