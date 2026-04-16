import { useState } from "react";
import toast from "react-hot-toast";
import AppShell from "../../components/layout/AppShell";
import api from "../../services/api";

const navItems = [
  { label: "Dashboard", to: "/employee" },
  { label: "Apply Leave", to: "/employee/apply" },
  { label: "My Leaves", to: "/employee/leaves" },
];

const initialForm = {
  leave_type: "casual",
  start_date: "",
  end_date: "",
  reason: "",
};

export default function ApplyLeavePage() {
  const [form, setForm] = useState(initialForm);
  const [loading, setLoading] = useState(false);

  const submit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      await api.post("/api/leaves/apply", form);
      toast.success("Leave request submitted.");
      setForm(initialForm);
    } catch (error) {
      toast.error(error.response?.data?.message || "Unable to apply for leave.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <AppShell navItems={navItems} title="Apply Leave">
      <div className="mx-auto max-w-2xl card">
        <form className="space-y-4" onSubmit={submit}>
          <select className="input" value={form.leave_type} onChange={(e) => setForm({ ...form, leave_type: e.target.value })}>
            <option value="casual">Casual</option>
            <option value="sick">Sick</option>
            <option value="paid">Paid</option>
          </select>
          <div className="grid gap-4 md:grid-cols-2">
            <input className="input" type="date" value={form.start_date} onChange={(e) => setForm({ ...form, start_date: e.target.value })} required />
            <input className="input" type="date" value={form.end_date} onChange={(e) => setForm({ ...form, end_date: e.target.value })} required />
          </div>
          <textarea className="input min-h-32" placeholder="Reason for leave" value={form.reason} onChange={(e) => setForm({ ...form, reason: e.target.value })} required />
          <button className="btn-primary" disabled={loading}>
            {loading ? "Submitting..." : "Submit Request"}
          </button>
        </form>
      </div>
    </AppShell>
  );
}
