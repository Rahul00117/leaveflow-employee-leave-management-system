import { useEffect, useState } from "react";
import AppShell from "../../components/layout/AppShell";
import Loader from "../../components/Loader";
import Table from "../../components/Table";
import api from "../../services/api";

const navItems = [
  { label: "Dashboard", to: "/employee" },
  { label: "Apply Leave", to: "/employee/apply" },
  { label: "My Leaves", to: "/employee/leaves" },
];

export default function MyLeavesPage() {
  const [data, setData] = useState(null);

  useEffect(() => {
    api.get("/api/leaves/my").then((res) => setData(res.data));
  }, []);

  return (
    <AppShell navItems={navItems} title="My Leaves">
      {!data ? (
        <Loader />
      ) : (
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
            { key: "reason", label: "Reason" },
            { key: "admin_comment", label: "Admin Comment" },
          ]}
          rows={data.items}
          emptyText="No leave history found."
        />
      )}
    </AppShell>
  );
}
