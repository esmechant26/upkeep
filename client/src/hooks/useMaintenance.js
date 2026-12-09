import { useCallback } from "react";

import { maintenanceApi } from "../services/api";
import { useResource } from "./useResource";
import { useAsync } from "./useAsync";

export function useMaintenance(assetId) {
  const fetchMaintenance = useCallback(() => maintenanceApi.getByAsset(assetId), [assetId]);

  const { data, setData, loading, error, refresh } = useResource(fetchMaintenance);

  const { execute, loading: saving, error: actionError, clearError } = useAsync();

  async function createRecord(values) {
    const record = await execute(() => maintenanceApi.create(assetId, values));

    setData((previous) => [record, ...(previous ?? [])]);

    return record;
  }

  async function updateRecord(recordId, values) {
    const updated = await execute(() => maintenanceApi.update(recordId, values));

    setData((previous) => (previous ?? []).map((record) => (record.id === recordId ? updated : record)));

    return updated;
  }

  async function deleteRecord(recordId) {
    await execute(() => maintenanceApi.remove(recordId));

    setData((previous) => (previous ?? []).filter((record) => record.id !== recordId));
  }

  return {
    records: data ?? [],
    loading,
    error,
    saving,
    actionError,
    clearError,
    refresh,
    createRecord,
    updateRecord,
    deleteRecord,
  };
}
