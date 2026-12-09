import { useState } from "react";
import { useMaintenance } from "../hooks/useMaintenance";
import MaintenanceForm from "./MaintenanceForm";
import MaintenanceCard from "./MaintenanceCard";
import Loading from "./Loading";
import ErrorMessage from "./ErrorMessage";
import EmptyState from "./EmptyState";

export default function MaintenanceSection({ assetId }) {
  const [showForm, setShowForm] = useState(false);
  const [editingRecord, setEditingRecord] = useState(null);
  const [generationMessage, setGenerationMessage] = useState(null);

  const { records, loading, error, saving, actionError, clearError, refresh, createRecord, updateRecord, deleteRecord, generating, generationError, clearGenerationError, generateRecommendations } =
    useMaintenance(assetId);

  const busy = saving || generating;

  const pending = records.filter((record) => record.status === "pending");

  const scheduled = records.filter((record) => record.status === "scheduled");

  const completed = records.filter((record) => record.status === "completed");

  const groups = [
    {
      title: "Suggested maintenance",
      records: pending,
    },
    {
      title: "Scheduled maintenance",
      records: scheduled,
    },
    {
      title: "Maintenance history",
      records: completed,
    },
  ];

  function openCreateForm() {
    clearError();
    setEditingRecord(null);
    setShowForm(true);
  }

  function openEditForm(record) {
    clearError();
    setEditingRecord(record);
    setShowForm(true);
  }

  function closeForm() {
    clearError();
    setEditingRecord(null);
    setShowForm(false);
  }

  async function handleSubmit(values) {
    if (editingRecord) {
      await updateRecord(editingRecord.id, values);
    } else {
      await createRecord(values);
    }

    closeForm();
  }

  async function changeStatus(record, status) {
    try {
      await updateRecord(record.id, { status });
    } catch {
      // Error is handled by useAsync.
    }
  }

  async function handleDelete(record) {
    const confirmed = window.confirm(`Remove "${record.title}"? This cannot be undone.`);

    if (!confirmed) return;

    try {
      await deleteRecord(record.id);
    } catch {
      // Error is handled by useAsync.
    }
  }

  async function handleGenerate() {
    clearGenerationError();
    setGenerationMessage(null);

    try {
      const recommendations = await generateRecommendations();

      if (recommendations.length === 0) {
        setGenerationMessage("No additional recommendations were found.");
      } else {
        const count = recommendations.length;
        const label = count === 1 ? "recommendation" : "recommendations";

        setGenerationMessage(`${count} new ${label} generated. Review them below.`);
      }
    } catch {
      // Error is handled by useAsync.
    }
  }

  return (
    <section className="maintenance-section">
      <div className="page-header">
        <div>
          <h2>Maintenance</h2>

          <p className="muted">Manage scheduled tasks and maintenance history.</p>
        </div>

        {!showForm && (
          <div className="button-group">
            <button className="button-secondary" onClick={openCreateForm} disabled={loading || Boolean(error) || busy}>
              Add maintenance
            </button>

            <button onClick={handleGenerate} disabled={loading || Boolean(error) || busy} aria-busy={generating}>
              {generating ? "Generating recommendations..." : "Generate AI recommendations"}
            </button>
          </div>
        )}
      </div>

      <div className="ai-notice">
        <p>AI recommendations use your asset details, usage, and existing maintenance information. Review all suggestions before approving them. Follow the manufacturer's maintenance guidance.</p>
      </div>

      {generating && (
        <div className="generation-status" role="status">
          <span className="loading-spinner" aria-hidden="true" />

          <div>
            <strong>Generating recommendations</strong>

            <p>Analyzing your asset and existing maintenance. This may take a moment.</p>
          </div>
        </div>
      )}

      <ErrorMessage message={generationError} />

      {generationMessage && !generating && (
        <p className="generation-message" role="status">
          {generationMessage}
        </p>
      )}

      {showForm && (
        <section className="form-panel">
          <h3>{editingRecord ? "Edit maintenance" : "New maintenance task"}</h3>

          <MaintenanceForm key={editingRecord?.id ?? "new"} record={editingRecord} onSubmit={handleSubmit} onCancel={closeForm} saving={saving} error={actionError} />
        </section>
      )}

      {loading && <Loading message="Loading maintenance..." />}

      {error && (
        <div>
          <ErrorMessage message={error} />

          <button onClick={refresh}>Retry</button>
        </div>
      )}

      {!showForm && <ErrorMessage message={actionError} />}

      {!loading && !error && records.length === 0 && (
        <EmptyState title="No maintenance records" message="Add a maintenance task manually or generate personalized AI recommendations to get started." />
      )}

      {!loading &&
        !error &&
        groups.map(
          (group) =>
            group.records.length > 0 && (
              <section className="maintenance-group" key={group.title}>
                <h3>
                  {group.title} ({group.records.length})
                </h3>

                <div className="maintenance-list">
                  {group.records.map((record) => (
                    <MaintenanceCard
                      key={record.id}
                      record={record}
                      onEdit={openEditForm}
                      onComplete={(record) => changeStatus(record, "completed")}
                      onReopen={(record) => changeStatus(record, "scheduled")}
                      onApprove={(record) => changeStatus(record, "scheduled")}
                      onDelete={handleDelete}
                      saving={busy || showForm}
                    />
                  ))}
                </div>
              </section>
            ),
        )}
    </section>
  );
}
