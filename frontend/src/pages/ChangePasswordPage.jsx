import { useState } from "react";
import toast from "react-hot-toast";
import { useNavigate } from "react-router-dom";
import AppShell from "../components/layout/AppShell";
import { useAuth } from "../context/AuthContext";
import api from "../services/api";

const navByRole = {
  admin: [
    { label: "Dashboard", to: "/admin" },
    { label: "Employees", to: "/admin/employees" },
    { label: "Leave Requests", to: "/admin/leaves" },
  ],
  employee: [
    { label: "Dashboard", to: "/employee" },
    { label: "Apply Leave", to: "/employee/apply" },
    { label: "My Leaves", to: "/employee/leaves" },
  ],
};

export default function ChangePasswordPage() {
  const navigate = useNavigate();
  const { user, refreshUser } = useAuth();
  const [form, setForm] = useState({ current_password: "", new_password: "" });
  const [loading, setLoading] = useState(false);

  const submit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      await api.post("/api/auth/change-password", form);
      await refreshUser();
      toast.success("Password updated.");
      navigate(user.role === "admin" ? "/admin" : "/employee");
    } catch (error) {
      toast.error(error.response?.data?.message || "Unable to update password.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <AppShell navItems={navByRole[user.role]} title="Change Password">
      <div className="mx-auto max-w-xl card">
        <form className="space-y-4" onSubmit={submit}>
          <input
            className="input"
            type="password"
            placeholder="Current password"
            value={form.current_password}
            onChange={(e) => setForm({ ...form, current_password: e.target.value })}
            required
          />
          <input
            className="input"
            type="password"
            placeholder="New password"
            value={form.new_password}
            onChange={(e) => setForm({ ...form, new_password: e.target.value })}
            required
          />
          <button className="btn-primary" disabled={loading}>
            {loading ? "Updating..." : "Update Password"}
          </button>
        </form>
      </div>
    </AppShell>
  );
}
