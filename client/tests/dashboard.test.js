import test from "node:test";
import assert from "node:assert/strict";

import { getDashboardSummary } from "../src/utils/dashboard.js";

const assets = [
  { id: 1, name: "Ford Maverick" },
  { id: 2, name: "Chainsaw" },
];

const records = [
  {
    id: 1,
    status: "scheduled",
    due_date: "2000-01-01",
    cost: 50,
  },
  {
    id: 2,
    status: "scheduled",
    due_date: "2099-01-01",
    cost: 75,
  },
  {
    id: 3,
    status: "completed",
    cost: 100,
  },
  {
    id: 4,
    status: "completed",
    cost: 25,
  },
  {
    id: 5,
    status: "pending",
    cost: 200,
  },
  {
    id: 6,
    status: "scheduled",
    due_date: null,
    cost: null,
  },
];

test("counts assets correctly", () => {
  const summary = getDashboardSummary(assets, records);

  assert.equal(summary.assetCount, 2);
});

test("counts maintenance statuses correctly", () => {
  const summary = getDashboardSummary(assets, records);

  assert.equal(summary.scheduledCount, 3);
  assert.equal(summary.completedCount, 2);
  assert.equal(summary.pendingCount, 1);
});

test("identifies overdue tasks", () => {
  const summary = getDashboardSummary(assets, records);

  assert.equal(summary.overdueCount, 1);
  assert.equal(summary.overdue[0].id, 1);
});

test("identifies upcoming tasks", () => {
  const summary = getDashboardSummary(assets, records);

  assert.equal(summary.upcoming.length, 1);
  assert.equal(summary.upcoming[0].id, 2);
});

test("identifies tasks without due dates", () => {
  const summary = getDashboardSummary(assets, records);

  assert.equal(summary.unscheduled.length, 1);
  assert.equal(summary.unscheduled[0].id, 6);
});

test("only includes completed costs in spending", () => {
  const summary = getDashboardSummary(assets, records);

  assert.equal(summary.totalSpent, 125);
});

test("handles missing completed costs", () => {
  const summary = getDashboardSummary([], [{ status: "completed", cost: null }]);

  assert.equal(summary.totalSpent, 0);
});

test("handles empty dashboard data", () => {
  const summary = getDashboardSummary([], []);

  assert.equal(summary.assetCount, 0);
  assert.equal(summary.scheduledCount, 0);
  assert.equal(summary.completedCount, 0);
  assert.equal(summary.overdueCount, 0);
  assert.equal(summary.totalSpent, 0);
  assert.deepEqual(summary.upcoming, []);
});
