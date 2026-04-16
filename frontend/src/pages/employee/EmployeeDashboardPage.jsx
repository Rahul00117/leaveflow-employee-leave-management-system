import { useEffect, useState } from "react";
import AppShell from "../../components/layout/AppShell";
import Loader from "../../components/Loader";
import StatCard from "../../components/StatCard";
import Table from "../../components/Table";
import { useAuth } from "../../context/AuthContext";
import api from "../../services/api";

const navItems = [
  { label: "Dashboard", to: "/employee" },
  { label: "Apply Leave", to: "/employee/apply" },
  { label: "My Leaves", to: "/employee/leaves" },
];

export default function EmployeeDashboardPage() {
  const { user } = useAuth();
  const [data, setData] = useState(null);

  useEffect(() => {
    api.get("/api/leaves/my").then((res) => setData(res.data));
  }, []);

  return (
    <AppShell navItems={navItems} title="Employee Dashboard">
      {!data ? (
        <Loader />
      ) : (
        <div className="space-y-6">
          <div className="card">
            <h2 className="text-2xl font-semibold">Welcome back, {user?.name}</h2>
            <p className="mt-2 text-sm text-slate-500">
              Track balances, leave usage, and your recent requests from one place.
            </p>
          </div>

          <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-5">
            <StatCard title="Casual Balance" value={data.metrics.balances.casual} />
            <StatCard title="Sick Balance" value={data.metrics.balances.sick} />
            <StatCard title="Paid Balance" value={data.metrics.balances.paid} />
            <StatCard title="Leaves This Month" value={data.metrics.leaves_this_month} />
            <StatCard title="Leaves This Year" value={data.metrics.leaves_this_year} />
          </div>

          <Table
            columns={[
              { key: "leave_type", label: "Type" },
              {
                key: "dates",
                label: "Dates",
                render: (row) => `${row.start_date} to ${row.end_date}`,
              },
              { key: "total_days", label: "Days" },
              { key: "status", label: "Status" },
              { key: "admin_comment", label: "Admin Comment" },
            ]}
            rows={data.metrics.recent_requests}
            emptyText="No recent leave requests."
          />
        </div>
      )}
    </AppShell>
  );
}
