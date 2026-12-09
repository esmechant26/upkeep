import { Link } from "react-router-dom";

import { useAuth } from "../hooks/useAuth";
import { useDashboard } from "../hooks/useDashboard";

import StatCard from "../components/StatCard";
import DashboardTaskList from "../components/DashboardTaskList";
import Loading from "../components/Loading";
import ErrorMessage from "../components/ErrorMessage";
import EmptyState from "../components/EmptyState";

import { formatCurrency } from "../utils/formatters";

export default function DashboardPage() {
  const { user } = useAuth();

  const { summary, assetsById, loading, error, refresh } = useDashboard();

  const stats = [
    {
      label: "Total assets",
      value: summary.assetCount,
      description: "Assets you manage",
    },
    {
      label: "Scheduled",
      value: summary.scheduledCount,
      description: "Open maintenance tasks",
    },
    {
      label: "Overdue",
      value: summary.overdueCount,
      description: "Tasks requiring attention",
      variant: summary.overdueCount > 0 ? "warning" : "default",
    },
    {
      label: "Completed",
      value: summary.completedCount,
      description: "Finished maintenance tasks",
    },
    {
      label: "Maintenance spending",
      value: formatCurrency(summary.totalSpent),
      description: "Recorded completed task costs",
    },
  ];

  return (
    <section>
      <div className="page-header">
        <div>
          <h1>Welcome, {user.username}</h1>

          <p className="muted">Keep track of what you own and what needs attention.</p>
        </div>

        <Link className="button-link" to="/assets">
          Manage assets
        </Link>
      </div>

      {loading && <Loading message="Loading dashboard..." />}

      {error && (
        <div>
          <ErrorMessage message={error} />
          <button onClick={refresh}>Retry</button>
        </div>
      )}

      {!loading && !error && (
        <>
          <div className="stats-grid">
            {stats.map((stat) => (
              <StatCard key={stat.label} {...stat} />
            ))}
          </div>

          {summary.assetCount === 0 ? (
            <EmptyState title="Let's get started" message="Add your first asset to start managing its maintenance.">
              <Link className="button-link" to="/assets">
                Add your first asset
              </Link>
            </EmptyState>
          ) : (
            <>
              {summary.pendingCount > 0 && (
                <section className="dashboard-panel">
                  <h2>Recommendations to review</h2>

                  <p>You have {summary.pendingCount} maintenance recommendations awaiting approval.</p>

                  <Link to="/assets">Review your assets →</Link>
                </section>
              )}

              <div className="dashboard-grid">
                <DashboardTaskList title="Overdue maintenance" records={summary.overdue} assetsById={assetsById} emptyMessage="You're all caught up." overdue />

                <DashboardTaskList title="Upcoming maintenance" records={summary.upcoming} assetsById={assetsById} emptyMessage="No upcoming maintenance." />

                <DashboardTaskList title="Tasks without a due date" records={summary.unscheduled} assetsById={assetsById} emptyMessage="All open tasks have due dates." />
              </div>
            </>
          )}
        </>
      )}
    </section>
  );
}
