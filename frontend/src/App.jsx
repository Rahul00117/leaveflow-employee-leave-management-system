import { Navigate, Route, Routes } from "react-router-dom";
import ProtectedRoute from "./components/ProtectedRoute";
import { useAuth } from "./context/AuthContext";
import Loader from "./components/Loader";
import LoginPage from "./pages/LoginPage";
import ChangePasswordPage from "./pages/ChangePasswordPage";
import AdminDashboardPage from "./pages/admin/AdminDashboardPage";
import EmployeesPage from "./pages/admin/EmployeesPage";
import AdminLeavesPage from "./pages/admin/AdminLeavesPage";
import EmployeeDashboardPage from "./pages/employee/EmployeeDashboardPage";
import ApplyLeavePage from "./pages/employee/ApplyLeavePage";
import MyLeavesPage from "./pages/employee/MyLeavesPage";

function RootRedirect() {
  const { user, loading } = useAuth();
  if (loading) return <Loader />;
  if (!user) return <Navigate to="/login" replace />;
  return <Navigate to={user.role === "admin" ? "/admin" : "/employee"} replace />;
}

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<RootRedirect />} />
      <Route path="/login" element={<LoginPage />} />

      <Route element={<ProtectedRoute roles={["admin", "employee"]} />}>
        <Route path="/change-password" element={<ChangePasswordPage />} />
      </Route>

      <Route element={<ProtectedRoute roles={["admin"]} />}>
        <Route path="/admin" element={<AdminDashboardPage />} />
        <Route path="/admin/employees" element={<EmployeesPage />} />
        <Route path="/admin/leaves" element={<AdminLeavesPage />} />
      </Route>

      <Route element={<ProtectedRoute roles={["employee"]} />}>
        <Route path="/employee" element={<EmployeeDashboardPage />} />
        <Route path="/employee/apply" element={<ApplyLeavePage />} />
        <Route path="/employee/leaves" element={<MyLeavesPage />} />
      </Route>
    </Routes>
  );
}
