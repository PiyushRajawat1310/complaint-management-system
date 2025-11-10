import React, { useState } from "react";
import API from "../services/api";

export default function Login() {
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");

  const handle = async () => {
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

      // Step 4: Save user data
      localStorage.setItem("user", JSON.stringify(userRes.data));

      // Step 5: Redirect based on role
      if (userRes.data.role === "admin") {
        window.location.href = "/admin-dashboard";
      } else {
        window.location.href = "/dashboard";
      }
    } catch (error) {
      console.error("Login error:", error);
      alert("Login failed. Please check your username or password.");
    }
  };

  return (
    <div className="container mt-5" style={{ maxWidth: "400px" }}>
      <h2 className="mb-4 text-center">Login</h2>
      <input
        className="form-control my-2"
        placeholder="Username"
        value={username}
        onChange={(e) => setUsername(e.target.value)}
      />
      <input
        className="form-control my-2"
        type="password"
        placeholder="Password"
        value={password}
        onChange={(e) => setPassword(e.target.value)}
      />
      <button onClick={handle} className="btn btn-primary w-100 mt-3">
        Login
      </button>
    </div>
  );
}

