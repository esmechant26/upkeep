import { useCallback } from "react";

import { assetsApi } from "../services/api";
import { useResource } from "./useResource";
import { useAsync } from "./useAsync";

export function useAsset(assetId) {
  const fetchAsset = useCallback(() => assetsApi.getById(assetId), [assetId]);

  const { data: asset, setData, loading, error, refresh } = useResource(fetchAsset);

  const { execute, loading: saving, error: actionError, clearError } = useAsync();

  async function updateAsset(values) {
    const updated = await execute(() => assetsApi.update(assetId, values));

    setData(updated);

    return updated;
  }

  async function deleteAsset() {
    await execute(() => assetsApi.remove(assetId));
  }

  return {
    asset,
    loading,
    error,
    saving,
    actionError,
    clearError,
    refresh,
    updateAsset,
    deleteAsset,
  };
}
