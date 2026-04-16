import { useEffect, useState } from "react";
import { BarChart, Bar, CartesianGrid, PieChart, Pie, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import AppShell from "../../components/layout/AppShell";
import Loader from "../../components/Loader";
import StatCard from "../../components/StatCard";
import api from "../../services/api";

const navItems = [
  { label: "Dashboard", to: "/admin" },
  { label: "Employees", to: "/admin/employees" },
  { label: "Leave Requests", to: "/admin/leaves" },
];

const colors = ["#2563eb", "#7c3aed", "#059669"];

export default function AdminDashboardPage() {
  const [data, setData] = useState(null);

  useEffect(() => {
    api.get("/api/admin/dashboard").then((res) => setData(res.data));
  }, []);

  return (
    <AppShell navItems={navItems} title="Admin Dashboard">
      {!data ? (
        <Loader />
      ) : (
        <div className="space-y-6">
          <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
            <StatCard title="Total Employees" value={data.total_employees} />
            <StatCard title="Pending Requests" value={data.pending_requests} />
            <StatCard title="Approved Requests" value={data.approved_requests} />
            <StatCard title="Rejected Requests" value={data.rejected_requests} />
            <StatCard title="Leaves This Month" value={data.leaves_this_month} />
            <StatCard title="Leaves This Year" value={data.leaves_this_year} />
          </div>

          <div className="grid gap-6 xl:grid-cols-2">
            <div className="card h-[360px]">
              <h3 className="mb-4 text-lg font-semibold">Leave Type Distribution</h3>
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie dataKey="value" data={data.leave_type_chart} outerRadius={110} label>
                    {data.leave_type_chart.map((entry, index) => (
                      <Cell key={entry.label} fill={colors[index % colors.length]} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            </div>

            <div className="card h-[360px]">
              <h3 className="mb-4 text-lg font-semibold">Monthly Trend</h3>
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data.monthly_trend_chart}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="month" />
                  <YAxis allowDecimals={false} />
                  <Tooltip />
                  <Bar dataKey="value" fill="#2563eb" radius={[8, 8, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </div>
        </div>
      )}
    </AppShell>
  );
}
