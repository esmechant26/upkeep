import { useState } from "react";

import { useAssets } from "../hooks/useAssets";

import AssetCard from "../components/AssetCard";
import AssetForm from "../components/AssetForm";
import EmptyState from "../components/EmptyState";
import Loading from "../components/Loading";
import ErrorMessage from "../components/ErrorMessage";

export default function AssetsPage() {
  const [showForm, setShowForm] = useState(false);

  const { assets, loading, error, saving, actionError, clearError, refresh, createAsset } = useAssets();

  function openForm() {
    clearError();
    setShowForm(true);
  }

  function closeForm() {
    clearError();
    setShowForm(false);
  }

  async function handleCreate(values) {
    await createAsset(values);
    closeForm();
  }

  return (
    <section>
      <div className="page-header">
        <div>
          <h1>My assets</h1>
          <p className="muted">Manage the things you own.</p>
        </div>

        {!showForm && (
          <button onClick={openForm} disabled={loading || Boolean(error)}>
            + Add asset
          </button>
        )}
      </div>

      {showForm && (
        <section className="form-panel">
          <h2>Add an asset</h2>

          <AssetForm onSubmit={handleCreate} onCancel={closeForm} saving={saving} error={actionError} />
        </section>
      )}

      {loading ? (
        <Loading message="Loading assets..." />
      ) : error ? (
        <div>
          <ErrorMessage message={error} />
          <button onClick={refresh}>Retry</button>
        </div>
      ) : assets.length === 0 ? (
        <EmptyState title="No assets yet" message="Add your first vehicle, tool, appliance or other possession.">
          {!showForm && <button onClick={openForm}>Add your first asset</button>}
        </EmptyState>
      ) : (
        <div className="asset-grid">
          {assets.map((asset) => (
            <AssetCard key={asset.id} asset={asset} />
          ))}
        </div>
      )}
    </section>
  );
}
