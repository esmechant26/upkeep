export function getToday() {
  const now = new Date();

  const year = now.getFullYear();
  const month = String(now.getMonth() + 1).padStart(2, "0");
  const day = String(now.getDate()).padStart(2, "0");

  return `${year}-${month}-${day}`;
}

export function getDashboardSummary(assets, records) {
  const today = getToday();

  const scheduled = records.filter((record) => record.status === "scheduled");

  const completed = records.filter((record) => record.status === "completed");

  const pending = records.filter((record) => record.status === "pending");

  const overdue = scheduled.filter((record) => record.due_date && record.due_date < today).sort((a, b) => a.due_date.localeCompare(b.due_date));

  const upcoming = scheduled.filter((record) => record.due_date && record.due_date >= today).sort((a, b) => a.due_date.localeCompare(b.due_date));

  const unscheduled = scheduled.filter((record) => !record.due_date);

  const totalSpent = completed.reduce((total, record) => total + Number(record.cost ?? 0), 0);

  return {
    assetCount: assets.length,
    scheduledCount: scheduled.length,
    completedCount: completed.length,
    pendingCount: pending.length,
    overdueCount: overdue.length,
    totalSpent,
    overdue,
    upcoming,
    unscheduled,
  };
}
