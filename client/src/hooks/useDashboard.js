import { useMemo } from "react";

import { assetsApi, maintenanceApi } from "../services/api";

import { useResource } from "./useResource";
import { getDashboardSummary } from "../utils/dashboard";

async function fetchDashboard() {
  const [assets, records] = await Promise.all([assetsApi.getAll(), maintenanceApi.getAll()]);

  return { assets, records };
}

export function useDashboard() {
  const { data, loading, error, refresh } = useResource(fetchDashboard);

  const summary = useMemo(() => getDashboardSummary(data?.assets ?? [], data?.records ?? []), [data]);

  const assetsById = useMemo(() => Object.fromEntries((data?.assets ?? []).map((asset) => [asset.id, asset])), [data]);

  return {
    summary,
    assetsById,
    loading,
    error,
    refresh,
  };
}
