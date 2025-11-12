import React, { useState } from "react";
import API from "../services/api";

export default function Login() {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handle = async () => {
    if (!username.trim() || !password.trim()) {
      setError("Please enter both username and password");
      return;
    }

    setLoading(true);
    setError("");

    try {
      // Step 1: Request JWT tokens
      const res = await API.post("/users/login/", { username, password });

      // Step 2: Save tokens to localStorage
      localStorage.setItem("access", res.data.access);
      localStorage.setItem("refresh", res.data.refresh);

      // Step 3: Fetch current user details
      const userRes = await API.get("/users/me/", {
        headers: { Authorization: `Bearer ${res.data.access}` },
      });

      // Step 4: Save user data with consistent keys
      localStorage.setItem("user", JSON.stringify(userRes.data));
      localStorage.setItem("role", userRes.data.role);
      localStorage.setItem("username", userRes.data.username);

      // Step 5: Redirect based on role
      if (userRes.data.role === "super_admin" || userRes.data.role === "dept_admin") {
        window.location.href = "/admin";
      } else if (userRes.data.role === "staff") {
        window.location.href = "/staff-panel";
      } else {
        window.location.href = "/dashboard";
      }
    } catch (error) {
      console.error("Login error:", error);
      setError(error.response?.data?.error || "Login failed. Please check your credentials.");
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter') {
      handle();
    }
  };

  return (
    <div className="container mt-5" style={{ maxWidth: "400px" }}>
      <h2 className="mb-4 text-center">Login</h2>
      {error && (
        <div className="alert alert-danger" role="alert">
          {error}
        </div>
      )}
      <input
        className="form-control my-2"
        placeholder="Username"
        value={username}
        onChange={(e) => setUsername(e.target.value)}
        onKeyPress={handleKeyPress}
        disabled={loading}
      />
      <input
        className="form-control my-2"
        type="password"
        placeholder="Password"
        value={password}
        onChange={(e) => setPassword(e.target.value)}
        onKeyPress={handleKeyPress}
        disabled={loading}
      />
      <button 
        onClick={handle} 
        className="btn btn-primary w-100 mt-3"
        disabled={loading}
      >
        {loading ? "Logging in..." : "Login"}
      </button>
    </div>
  );
}

