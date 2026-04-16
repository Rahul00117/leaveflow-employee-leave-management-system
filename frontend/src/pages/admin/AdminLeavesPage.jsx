import { useEffect, useMemo, useState } from "react";
import toast from "react-hot-toast";
import AppShell from "../../components/layout/AppShell";
import Table from "../../components/Table";
import api from "../../services/api";

const navItems = [
  { label: "Dashboard", to: "/admin" },
  { label: "Employees", to: "/admin/employees" },
  { label: "Leave Requests", to: "/admin/leaves" },
];

export default function AdminLeavesPage() {
  const [filters, setFilters] = useState({ status: "", month: "", year: "", employee_id: "" });
  const [leaves, setLeaves] = useState([]);

  const fetchLeaves = async () => {
    const res = await api.get("/api/admin/leaves", { params: filters });
    setLeaves(res.data.items);
  };

  useEffect(() => {
    fetchLeaves();
  }, [filters.status, filters.month, filters.year, filters.employee_id]);

  const updateStatus = async (leave, action) => {
    const admin_comment = window.prompt(`Add admin comment for ${action}:`, leave.admin_comment || "") ?? "";
    try {
      await api.put(`/api/admin/leaves/${leave.id}/${action}`, { admin_comment });
      toast.success(`Leave ${action}d successfully.`);
      fetchLeaves();
    } catch (error) {
      toast.error(error.response?.data?.message || `Unable to ${action} leave.`);
    }
  };

  const columns = useMemo(
    () => [
      { key: "employee_name", label: "Employee" },
      { key: "leave_type", label: "Type" },
      {
        key: "dates",
        label: "Dates",
        render: (row) => `${row.start_date} to ${row.end_date}`,
      },
      { key: "total_days", label: "Days" },
      { key: "status", label: "Status" },
      { key: "reason", label: "Reason" },
      { key: "admin_comment", label: "Admin Comment" },
      {
        key: "actions",
        label: "Actions",
        render: (row) =>
          row.status === "pending" ? (
            <div className="flex gap-2">
              <button className="btn-primary !px-3 !py-2" onClick={() => updateStatus(row, "approve")}>
                Approve
              </button>
              <button className="btn-danger !px-3 !py-2" onClick={() => updateStatus(row, "reject")}>
                Reject
              </button>
            </div>
          ) : (
            "-"
          ),
      },
    ],
    []
  );

  return (
    <AppShell navItems={navItems} title="Leave Requests">
      <div className="space-y-4">
        <div className="card flex flex-col gap-3 md:flex-row">
          <select className="input" value={filters.status} onChange={(e) => setFilters({ ...filters, status: e.target.value })}>
            <option value="">All Statuses</option>
            <option value="pending">Pending</option>
            <option value="approved">Approved</option>
            <option value="rejected">Rejected</option>
          </select>
          <input
            className="input"
            placeholder="Employee numeric ID"
            value={filters.employee_id}
            onChange={(e) => setFilters({ ...filters, employee_id: e.target.value })}
          />
          <input className="input" type="number" placeholder="Month" value={filters.month} onChange={(e) => setFilters({ ...filters, month: e.target.value })} />
          <input className="input" type="number" placeholder="Year" value={filters.year} onChange={(e) => setFilters({ ...filters, year: e.target.value })} />
        </div>
        <Table columns={columns} rows={leaves} />
      </div>
    </AppShell>
  );
}
