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

const initialForm = {
  name: "",
  email: "",
  department: "",
  phone: "",
  joining_date: "",
  is_active: true,
};

export default function EmployeesPage() {
  const [employees, setEmployees] = useState([]);
  const [filters, setFilters] = useState({
    search: "",
    status: "",
    department: "",
    sort_by: "created_at",
    sort_dir: "desc",
    page: 1,
    per_page: 10,
  });
  const [pagination, setPagination] = useState({ page: 1, pages: 1, total: 0 });
  const [form, setForm] = useState(initialForm);
  const [photo, setPhoto] = useState(null);
  const [selectedEmployee, setSelectedEmployee] = useState(null);
  const [loading, setLoading] = useState(false);

  const fetchEmployees = async () => {
    setLoading(true);
    try {
      const res = await api.get("/api/admin/employees", { params: filters });
      setEmployees(res.data.items);
      setPagination({ page: res.data.page, pages: res.data.pages, total: res.data.total });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchEmployees();
  }, [filters.search, filters.status, filters.department, filters.sort_by, filters.sort_dir, filters.page, filters.per_page]);

  const submitEmployee = async (e) => {
    e.preventDefault();
    try {
      const payload = new FormData();
      Object.entries(form).forEach(([key, value]) => payload.append(key, value));
      if (photo) payload.append("photo", photo);

      if (selectedEmployee) {
        await api.put(`/api/admin/employees/${selectedEmployee.id}`, payload);
        toast.success("Employee updated.");
      } else {
        await api.post("/api/admin/employees", payload);
        toast.success("Employee created.");
      }
      setForm(initialForm);
      setPhoto(null);
      setSelectedEmployee(null);
      fetchEmployees();
    } catch (error) {
      toast.error(error.response?.data?.message || "Unable to save employee.");
    }
  };

  const startEdit = (employee) => {
    setSelectedEmployee(employee);
    setForm({
      name: employee.name || "",
      email: employee.email || "",
      department: employee.department || "",
      phone: employee.phone || "",
      joining_date: employee.joining_date || "",
      is_active: employee.is_active,
    });
  };

  const removeEmployee = async (employee) => {
    if (!window.confirm(`Delete ${employee.name}? This will remove leave records too.`)) return;
    await api.delete(`/api/admin/employees/${employee.id}`);
    toast.success("Employee deleted.");
    fetchEmployees();
  };

  const resetPassword = async (employee) => {
    const res = await api.post(`/api/admin/employees/${employee.id}/reset-password`);
    toast.success(`Password reset to ${res.data.password}`);
  };

  const downloadReport = async (employee) => {
    const res = await api.get(`/api/admin/export/employee/${employee.id}`, {
      params: { format: "excel" },
      responseType: "blob",
    });
    const url = window.URL.createObjectURL(res.data);
    const link = document.createElement("a");
    link.href = url;
    link.download = `${employee.employee_id}.xlsx`;
    link.click();
  };

  const columns = useMemo(
    () => [
      {
        key: "name",
        label: "Employee",
        render: (employee) => (
          <div className="flex items-center gap-3">
            {employee.photo_path ? (
              <img
                src={`${import.meta.env.VITE_API_URL || "http://127.0.0.1:5000"}${employee.photo_path}`}
                alt={employee.name}
                className="h-10 w-10 rounded-full object-cover"
              />
            ) : (
              <div className="flex h-10 w-10 items-center justify-center rounded-full bg-blue-100 font-semibold text-blue-700">
                {employee.name.charAt(0)}
              </div>
            )}
            <div>
              <p className="font-medium">{employee.name}</p>
              <p className="text-xs text-slate-500">{employee.email}</p>
            </div>
          </div>
        ),
      },
      { key: "employee_id", label: "Employee ID" },
      { key: "department", label: "Department" },
      { key: "joining_date", label: "Joining Date" },
      {
        key: "status",
        label: "Status",
        render: (employee) => (employee.is_active ? "Active" : "Inactive"),
      },
      {
        key: "balances",
        label: "Balances",
        render: (employee) =>
          `C:${employee.leave_balance?.casual ?? 0} S:${employee.leave_balance?.sick ?? 0} P:${employee.leave_balance?.paid ?? 0}`,
      },
      { key: "leaves_this_month", label: "Month" },
      { key: "leaves_this_year", label: "Year" },
      {
        key: "actions",
        label: "Actions",
        render: (employee) => (
          <div className="flex flex-wrap gap-2">
            <button className="btn-secondary !px-3 !py-2" onClick={() => startEdit(employee)}>
              View
            </button>
            <button className="btn-secondary !px-3 !py-2" onClick={() => startEdit(employee)}>
              Edit
            </button>
            <button className="btn-secondary !px-3 !py-2" onClick={() => resetPassword(employee)}>
              Reset Password
            </button>
            <button className="btn-secondary !px-3 !py-2" onClick={() => downloadReport(employee)}>
              Report
            </button>
            <button className="btn-danger !px-3 !py-2" onClick={() => removeEmployee(employee)}>
              Delete
            </button>
          </div>
        ),
      },
    ],
    []
  );

  return (
    <AppShell navItems={navItems} title="Employees">
      <div className="grid gap-6 xl:grid-cols-[380px,1fr]">
        <form className="card space-y-4" onSubmit={submitEmployee}>
          <div>
            <h3 className="text-lg font-semibold">{selectedEmployee ? "Edit Employee" : "Create Employee"}</h3>
            <p className="text-sm text-slate-500">Employee password defaults to employee ID.</p>
          </div>
          <input className="input" placeholder="Name" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} required />
          <input className="input" placeholder="Email" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} required />
          <input className="input" placeholder="Department" value={form.department} onChange={(e) => setForm({ ...form, department: e.target.value })} required />
          <input className="input" placeholder="Phone" value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} required />
          <input className="input" type="date" value={form.joining_date} onChange={(e) => setForm({ ...form, joining_date: e.target.value })} required />
          <input className="input" type="file" accept="image/*" onChange={(e) => setPhoto(e.target.files?.[0] || null)} />
          {selectedEmployee ? (
            <select className="input" value={String(form.is_active)} onChange={(e) => setForm({ ...form, is_active: e.target.value === "true" })}>
              <option value="true">Active</option>
              <option value="false">Inactive</option>
            </select>
          ) : null}
          <div className="flex gap-3">
            <button className="btn-primary" type="submit">
              {selectedEmployee ? "Update" : "Create"}
            </button>
            {selectedEmployee ? (
              <button className="btn-secondary" type="button" onClick={() => {
                setSelectedEmployee(null);
                setForm(initialForm);
                setPhoto(null);
              }}>
                Cancel
              </button>
            ) : null}
          </div>
        </form>

        <div className="space-y-4">
          <div className="card flex flex-col gap-3 md:flex-row">
            <input
              className="input"
              placeholder="Search name, email, ID, department"
              value={filters.search}
              onChange={(e) => setFilters({ ...filters, search: e.target.value, page: 1 })}
            />
            <input
              className="input"
              placeholder="Department"
              value={filters.department}
              onChange={(e) => setFilters({ ...filters, department: e.target.value, page: 1 })}
            />
            <select className="input" value={filters.status} onChange={(e) => setFilters({ ...filters, status: e.target.value, page: 1 })}>
              <option value="">All Statuses</option>
              <option value="active">Active</option>
              <option value="inactive">Inactive</option>
            </select>
            <select className="input" value={filters.sort_by} onChange={(e) => setFilters({ ...filters, sort_by: e.target.value, page: 1 })}>
              <option value="created_at">Created</option>
              <option value="name">Name</option>
              <option value="department">Department</option>
              <option value="joining_date">Joining Date</option>
            </select>
          </div>
          <Table columns={columns} rows={employees} emptyText={loading ? "Loading employees..." : "No employees found."} />
          <div className="flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
            <p className="text-sm text-slate-500">
              Page {pagination.page} of {Math.max(pagination.pages, 1)} • {pagination.total} employees
            </p>
            <div className="flex gap-2">
              <button
                className="btn-secondary"
                disabled={pagination.page <= 1}
                onClick={() => setFilters({ ...filters, page: Math.max(filters.page - 1, 1) })}
              >
                Previous
              </button>
              <button
                className="btn-secondary"
                disabled={pagination.page >= pagination.pages}
                onClick={() => setFilters({ ...filters, page: Math.min(filters.page + 1, pagination.pages || 1) })}
              >
                Next
              </button>
            </div>
            <button
              className="btn-secondary"
              onClick={async () => {
                const res = await api.get("/api/admin/export/all", {
                  params: { format: "excel" },
                  responseType: "blob",
                });
                const url = window.URL.createObjectURL(res.data);
                const link = document.createElement("a");
                link.href = url;
                link.download = "employees.xlsx";
                link.click();
              }}
            >
              Export All Employees
            </button>
          </div>
        </div>
      </div>
    </AppShell>
  );
}
