import { formatCurrency, formatDate } from "../utils/formatters";

const STATUS_LABELS = {
  pending: "Awaiting approval",
  scheduled: "Scheduled",
  completed: "Completed",
};

export default function MaintenanceCard({ record, onEdit, onComplete, onReopen, onDelete, onApprove, saving = false }) {
  const isPending = record.status === "pending";
  const isCompleted = record.status === "completed";

  return (
    <article className="maintenance-card">
      <div className="maintenance-card-header">
        <div>
          <h3>{record.title}</h3>

          {record.source === "ai" && <span className="source-label">AI suggested</span>}
        </div>

        <span className={`status-label status-${record.status}`}>{STATUS_LABELS[record.status]}</span>
      </div>

      {record.description && <p className="maintenance-description">{record.description}</p>}

      <dl className="maintenance-meta">
        {record.interval && (
          <div>
            <dt>Interval</dt>
            <dd>{record.interval}</dd>
          </div>
        )}

        {record.due_date && (
          <div>
            <dt>Due date</dt>
            <dd>{formatDate(record.due_date)}</dd>
          </div>
        )}

        {record.cost != null && (
          <div>
            <dt>Cost</dt>
            <dd>{formatCurrency(record.cost)}</dd>
          </div>
        )}

        {record.completed_date && (
          <div>
            <dt>Completed</dt>
            <dd>{formatDate(record.completed_date)}</dd>
          </div>
        )}
      </dl>

      <div className="button-group">
        {isPending ? (
          <button onClick={() => onApprove(record)} disabled={saving}>
            Approve
          </button>
        ) : isCompleted ? (
          <button className="button-secondary" onClick={() => onReopen(record)} disabled={saving}>
            Reopen
          </button>
        ) : (
          <button onClick={() => onComplete(record)} disabled={saving}>
            Mark complete
          </button>
        )}

        <button className="button-secondary" onClick={() => onEdit(record)} disabled={saving}>
          Edit
        </button>

        <button className="button-danger" onClick={() => onDelete(record)} disabled={saving}>
          {isPending ? "Dismiss" : "Delete"}
        </button>
      </div>
    </article>
  );
}
