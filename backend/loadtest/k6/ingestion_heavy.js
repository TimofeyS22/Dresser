import { group, sleep } from "k6";
import { Trend } from "k6/metrics";

import { expectOk, get } from "./common.js";

const trendMetrics = new Trend("ingestion_metrics_duration_ms");
const trendStatus = new Trend("ingestion_status_duration_ms");
const trendTrends = new Trend("ingestion_trends_duration_ms");
const trendRunsDb = new Trend("ingestion_runs_db_duration_ms");

const vus = Number(__ENV.INGESTION_VUS || 1);
const duration = __ENV.INGESTION_DURATION || "2m";
const sleepSeconds = Number(__ENV.INGESTION_SLEEP_SECONDS || 4.0);

export const options = {
  scenarios: {
    ingestion_heavy: {
      executor: "constant-vus",
      vus,
      duration,
      gracefulStop: "10s",
    },
  },
  thresholds: {
    http_req_failed: ["rate<0.02"],
    http_req_duration: ["p(95)<1200", "p(99)<2000"],
    checks: ["rate>0.98"],
    ingestion_metrics_duration_ms: ["p(95)<1000"],
    ingestion_status_duration_ms: ["p(95)<1000"],
    ingestion_trends_duration_ms: ["p(95)<1400"],
    ingestion_runs_db_duration_ms: ["p(95)<1400"],
  },
};

export default function () {
  const route = __ITER % 4;
  if (route === 0) {
    group("ingestion-status", () => {
      const status = get("/api/v1/ingestion/status");
      trendStatus.add(status.timings.duration);
      expectOk(status, "ingestion-status");
    });
  } else if (route === 1) {
    group("ingestion-metrics", () => {
      const metrics = get("/api/v1/ingestion/metrics");
      trendMetrics.add(metrics.timings.duration);
      expectOk(metrics, "ingestion-metrics");
    });
  } else if (route === 2) {
    group("ingestion-trends", () => {
    const trends = get("/api/v1/ingestion/trends/daily?days=14");
    trendTrends.add(trends.timings.duration);
    expectOk(trends, "ingestion-trends");
    });
  } else {
    group("ingestion-runs-db", () => {
    const runsDb = get("/api/v1/ingestion/runs/db?days=14&limit=50");
    trendRunsDb.add(runsDb.timings.duration);
    expectOk(runsDb, "ingestion-runs-db");
    });
  }

  sleep(sleepSeconds);
}
