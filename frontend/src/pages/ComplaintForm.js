import React, {useState, useEffect} from "react";
import API, { ai } from "../services/api";

export default function ComplaintForm(){
  const [title,setTitle]=useState("");
  const [description,setDescription]=useState("");
  const [category,setCategory]=useState("");
  const [department,setDepartment]=useState("");
  const [departments,setDepartments]=useState([]);
  const [suggestion,setSuggestion]=useState(null);
  const [loadingAI,setLoadingAI]=useState(false);

  // Available categories
  const categories = [
    "Academic Issues",
    "Facility Problems",
    "Harassment",
    "Administrative Issues",
    "IT/Technical Problems",
    "Hostel Issues",
    "Library Issues"
  ];

  // Category to Department mapping
  const categoryToDepartment = {
    "Academic Issues": "Academic Department",
    "Facility Problems": "Facilities Department",
    "Harassment": "Disciplinary Committee",
    "Administrative Issues": "Administration Office",
    "IT/Technical Problems": "IT Department",
    "Hostel Issues": "Hostel Management",
    "Library Issues": "Library Department"
  };

  useEffect(()=>{
    // load departments once
    const fetchDeps = async () => {
      try {
        const r = await API.get("/departments/");
        setDepartments(r.data);
      } catch (e) {
        setDepartments([]);
      }
    };
    fetchDeps();
  }, []);

  useEffect(()=>{
    const run = async () => {
      if (description && description.length > 20) {
        setLoadingAI(true);
        try {
          const res = await ai.classify(description);
          setSuggestion(res);
          
          // Auto-select category and department based on AI
          const aiCategory = res.category || res.ai_category;
          if (aiCategory) {
            // Auto-select category
            setCategory(aiCategory);
            
            // Auto-select department based on category
            if (categoryToDepartment[aiCategory]) {
              const deptName = categoryToDepartment[aiCategory];
              const dept = departments.find(d => d.name === deptName);
              if (dept) {
                setDepartment(dept.id.toString());
              }
            }
          }
        } catch (e) {
          setSuggestion(null);
        } finally {
          setLoadingAI(false);
        }
      } else {
        setSuggestion(null);
      }
    };
    // debounce
    const t = setTimeout(run, 400);
    return () => clearTimeout(t);
  }, [description, departments]);

  const submit = async ()=>{
    if (!title.trim() || !description.trim()) {
      alert("Please fill in title and description");
      return;
    }
    
    const payload = { title, description };
    if (department) payload.department = parseInt(department);
    // Note: category is NOT sent - AI will detect it on backend
    // The category dropdown is just for user reference
    
    try {
      await API.post("/complaints/", payload);
      alert("Complaint submitted successfully!");
      setTitle(""); 
      setDescription(""); 
      setCategory(""); 
      setDepartment("");
      setSuggestion(null);
    } catch (err) {
      const errorMsg = err.response?.data?.detail || err.response?.data || err.message;
      alert("Failed to submit: " + JSON.stringify(errorMsg));
      console.error("Submit error:", err.response?.data);
    }
  };

  return (
    <div className="container mt-4">
      <h3>Submit Complaint</h3>
      
      <div className="mb-3">
        <label className="form-label">Title <span className="text-danger">*</span></label>
        <input 
          className="form-control" 
          placeholder="Brief summary of your complaint" 
          value={title} 
          onChange={e=>setTitle(e.target.value)} 
        />
      </div>

      <div className="mb-3">
        <label className="form-label">Description <span className="text-danger">*</span></label>
        <textarea 
          className="form-control" 
          rows="4"
          placeholder="Describe your complaint in detail (at least 20 characters for AI suggestions)" 
          value={description} 
          onChange={e=>setDescription(e.target.value)} 
        />
      </div>

      <div className="row">
        <div className="col-md-6 mb-3">
          <label className="form-label">
            Category {suggestion && category && <span className="badge bg-success ms-2">AI Selected</span>}
          </label>
          <select 
            className="form-select" 
            value={category}
            onChange={e=>setCategory(e.target.value)}
          >
            <option value="">Let AI suggest category</option>
            {categories.map(cat => (
              <option value={cat} key={cat}>{cat}</option>
            ))}
          </select>
          <div className="form-text">AI will auto-select based on your description</div>
        </div>

        <div className="col-md-6 mb-3">
          <label className="form-label">
            Department {suggestion && department && <span className="badge bg-success ms-2">AI Selected</span>}
          </label>
          <select 
            className="form-select" 
            value={department}
            onChange={e=>setDepartment(e.target.value)}
          >
            <option value="">Let AI suggest department</option>
            {departments.map(d => (
              <option value={d.id} key={d.id}>{d.name}</option>
            ))}
          </select>
          <div className="form-text">AI will auto-select based on category</div>
        </div>
      </div>

      <button className="btn btn-success btn-lg" onClick={submit}>
        Submit Complaint
      </button>
    </div>
  );
}

