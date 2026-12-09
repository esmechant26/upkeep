import { Link } from "react-router-dom";

import { formatDate, formatCurrency } from "../utils/formatters";

export default function DashboardTaskList({ title, records, assetsById, emptyMessage, overdue = false }) {
  return (
    <section className="dashboard-panel">
      <div className="dashboard-panel-header">
        <h2>{title}</h2>

        <span className="task-count">{records.length}</span>
      </div>

      {records.length === 0 ? (
        <p className="muted">{emptyMessage}</p>
      ) : (
        <ul className="dashboard-task-list">
          {records.map((record) => {
            const asset = assetsById[record.asset_id];

            return (
              <li key={record.id}>
                <Link className="dashboard-task" to={`/assets/${record.asset_id}`}>
                  <div className="dashboard-task-info">
                    <h3>{record.title}</h3>

                    <p className="muted">{asset?.name ?? "Unknown asset"}</p>
                  </div>

                  <div className="dashboard-task-meta">
                    <span className={overdue ? "overdue-date" : ""}>{record.due_date ? formatDate(record.due_date) : "No due date"}</span>

                    {record.cost != null && <span className="muted">{formatCurrency(record.cost)}</span>}
                  </div>

                  <span aria-hidden="true">→</span>
                </Link>
              </li>
            );
          })}
        </ul>
      )}
    </section>
  );
}
