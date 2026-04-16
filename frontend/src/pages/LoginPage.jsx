import { useState } from "react";
import { useNavigate } from "react-router-dom";
import toast from "react-hot-toast";
import { useAuth } from "../context/AuthContext";

export default function LoginPage() {
  const navigate = useNavigate();
  const { login } = useAuth();
  const [form, setForm] = useState({ identifier: "", password: "" });
  const [loading, setLoading] = useState(false);

  const submit = async (event) => {
    event.preventDefault();
    setLoading(true);
    try {
      const user = await login(form);
      toast.success("Login successful.");
      navigate(user.role === "admin" ? "/admin" : "/employee");
    } catch (error) {
      toast.error(error.response?.data?.message || "Login failed.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-slate-100 px-4">
      <div className="w-full max-w-md rounded-3xl bg-white p-8 shadow-xl">
        <p className="text-sm uppercase tracking-[0.2em] text-blue-600">LeaveFlow</p>
        <h1 className="mt-3 text-3xl font-semibold text-slate-900">Employee Leave Management</h1>
        <p className="mt-2 text-sm text-slate-500">
          Sign in using your email or employee ID.
        </p>
        <form className="mt-8 space-y-4" onSubmit={submit}>
          <input
            className="input"
            placeholder="Email or Employee ID"
            value={form.identifier}
            onChange={(e) => setForm({ ...form, identifier: e.target.value })}
            required
          />
          <input
            className="input"
            placeholder="Password"
            type="password"
            value={form.password}
            onChange={(e) => setForm({ ...form, password: e.target.value })}
            required
          />
          <button className="btn-primary w-full" disabled={loading}>
            {loading ? "Signing in..." : "Login"}
          </button>
        </form>
        <div className="mt-6 rounded-xl bg-slate-50 p-4 text-sm text-slate-600">
          <p className="font-medium text-slate-800">Default admin</p>
          <p>Email: admin@company.com</p>
          <p>Password: Admin@123</p>
        </div>
      </div>
    </div>
  );
}
