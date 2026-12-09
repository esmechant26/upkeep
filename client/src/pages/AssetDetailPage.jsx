import { useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";

import { useAsset } from "../hooks/useAsset";

import AssetDetails from "../components/AssetDetails";
import AssetForm from "../components/AssetForm";
import MaintenanceSection from "../components/MaintenanceSection";
import Loading from "../components/Loading";
import ErrorMessage from "../components/ErrorMessage";

export default function AssetDetailPage() {
  const { assetId } = useParams();

  return <AssetDetailContent key={assetId} assetId={assetId} />;
}

function AssetDetailContent({ assetId }) {
  const navigate = useNavigate();
  const [editing, setEditing] = useState(false);

  const { asset, loading, error, saving, actionError, clearError, refresh, updateAsset, deleteAsset } = useAsset(assetId);

  function startEditing() {
    clearError();
    setEditing(true);
  }

  function cancelEditing() {
    clearError();
    setEditing(false);
  }

  async function handleUpdate(values) {
    await updateAsset(values);
    setEditing(false);
  }

  async function handleDelete() {
    const confirmed = window.confirm(`Delete "${asset.name}"? This will also permanently delete its maintenance records.`);

    if (!confirmed) {
      return;
    }

    try {
      await deleteAsset();
      navigate("/assets", { replace: true });
    } catch {
      // Error is handled by useAsync.
    }
  }

  if (loading) {
    return <Loading message="Loading asset..." />;
  }

  if (error || !asset) {
    return (
      <section>
        <Link to="/assets">← Back to assets</Link>

        <ErrorMessage message={error || "Asset not found."} />

        <button onClick={refresh}>Retry</button>
      </section>
    );
  }

  return (
    <section>
      <Link className="back-link" to="/assets">
        ← Back to assets
      </Link>

      <div className="page-header">
        <div>
          <span className="category-label">{asset.category}</span>

          <h1>{asset.name}</h1>
        </div>

        {!editing && (
          <div className="button-group">
            <button className="button-secondary" onClick={startEditing} disabled={saving}>
              Edit asset
            </button>

            <button className="button-danger" onClick={handleDelete} disabled={saving}>
              {saving ? "Please wait..." : "Delete asset"}
            </button>
          </div>
        )}
      </div>

      {editing ? (
        <section className="form-panel">
          <h2>Edit asset</h2>

          <AssetForm asset={asset} onSubmit={handleUpdate} onCancel={cancelEditing} saving={saving} error={actionError} />
        </section>
      ) : (
        <>
          <ErrorMessage message={actionError} />
          <AssetDetails asset={asset} />
        </>
      )}

      <MaintenanceSection assetId={asset.id} />
    </section>
  );
}
