import React, { useEffect, useState } from "react";
import { reports } from "../services/api";
import {
  LineChart, Line, CartesianGrid, XAxis, YAxis, Tooltip,
  ResponsiveContainer, PieChart, Pie, Cell, Legend
} from "recharts";

const COLORS = ["#0088FE", "#00C49F", "#FFBB28", "#FF8042", "#AA66CC"];

export default function AnalyticsDashboard() {
  const [summary, setSummary] = useState(null);
  const [trend, setTrend] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const load = async () => {
      setLoading(true);
      setError(null);
      try {
        const [s, t, top] = await Promise.all([
          reports.summary(),
          reports.trends(30),
          reports.topCategories(),
        ]);
        setSummary({ ...s, top_categories: top.top_categories });
        setTrend((t.trend || []).map(d => ({ day: d.day, count: d.count })));
      } catch (e) {
        setError(e?.response?.data || e.message);
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  if (loading) return <div className="container mt-4">Loading analytics...</div>;
  if (error) return <div className="container mt-4 text-danger">Error: {JSON.stringify(error)}</div>;

  const pieData = (summary?.by_status || []).map(s => ({ name: s.status, value: s.count }));
  const topCats = (summary?.top_categories || []).map((x, i) => ({ name: x.ai_category || "Uncategorized", value: x.count }));

  return (
    <div className="container mt-4">
      <h3>Analytics Dashboard</h3>
      <div className="row mt-3">
        <div className="col-md-3">
          <div className="card p-3">
            <div>Total</div>
            <div className="display-6">{summary?.total ?? 0}</div>
          </div>
        </div>
        <div className="col-md-3">
          <div className="card p-3">
            <div>Resolved</div>
            <div className="display-6">{summary?.resolved ?? 0}</div>
          </div>
        </div>
        <div className="col-md-3">
          <div className="card p-3">
            <div>Resolution Rate</div>
            <div className="display-6">{summary?.resolution_rate ?? 0}%</div>
          </div>
        </div>
      </div>

      <div className="row mt-4">
        <div className="col-md-8">
          <div className="card p-3">
            <h6>Complaints Trend (last 30 days)</h6>
            <div style={{ width: "100%", height: 260 }}>
              <ResponsiveContainer>
                <LineChart data={trend}>
                  <Line type="monotone" dataKey="count" stroke="#0088FE" />
                  <CartesianGrid stroke="#ccc" strokeDasharray="5 5" />
                  <XAxis dataKey="day" hide={false} />
                  <YAxis allowDecimals={false} />
                  <Tooltip />
                </LineChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
        <div className="col-md-4">
          <div className="card p-3">
            <h6>Status Breakdown</h6>
            <div style={{ width: "100%", height: 260 }}>
              <ResponsiveContainer>
                <PieChart>
                  <Pie dataKey="value" data={pieData} label>
                    {pieData.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                    ))}
                  </Pie>
                  <Legend />
                </PieChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      </div>

      <div className="row mt-4">
        <div className="col-md-6">
          <div className="card p-3">
            <h6>Top Categories</h6>
            <ul className="list-group">
              {topCats.map((x, i) => (
                <li className="list-group-item d-flex justify-content-between" key={i}>
                  <span>{x.name}</span>
                  <span className="badge bg-primary rounded-pill">{x.value}</span>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
}
