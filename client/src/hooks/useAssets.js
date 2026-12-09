import { assetsApi } from "../services/api";
import { useResource } from "./useResource";
import { useAsync } from "./useAsync";

export function useAssets() {
  const { data, setData, loading, error, refresh } = useResource(assetsApi.getAll);

  const { execute, loading: saving, error: actionError, clearError } = useAsync();

  async function createAsset(values) {
    const asset = await execute(() => assetsApi.create(values));

    setData((previous) => [asset, ...(previous ?? [])]);

    return asset;
  }

  return {
    assets: data ?? [],
    loading,
    error,
    saving,
    actionError,
    clearError,
    refresh,
    createAsset,
  };
}
