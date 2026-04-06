import { group, sleep } from "k6";
import { Trend } from "k6/metrics";

import { expectOk, get } from "./common.js";

const trendFeed = new Trend("read_feed_duration_ms");
const trendSearch = new Trend("read_search_duration_ms");

const vus = Number(__ENV.READ_VUS || 3);
const duration = __ENV.READ_DURATION || "2m";
const sleepSeconds = Number(__ENV.READ_SLEEP_SECONDS || 1.0);

export const options = {
  scenarios: {
    read_heavy: {
      executor: "constant-vus",
      vus,
      duration,
      gracefulStop: "10s",
    },
  },
  thresholds: {
    http_req_failed: ["rate<0.01"],
    http_req_duration: ["p(95)<800", "p(99)<1200"],
    checks: ["rate>0.99"],
    read_feed_duration_ms: ["p(95)<900"],
    read_search_duration_ms: ["p(95)<1000"],
  },
};

export default function () {
  const route = __ITER % 3;
  if (route === 0) {
    group("health", () => {
      const health = get("/health");
      expectOk(health, "health");
    });
  } else if (route === 1) {
    group("outfits-feed", () => {
    const feed = get("/api/v1/outfits/feed?page=1&size=20");
    trendFeed.add(feed.timings.duration);
    expectOk(feed, "outfits-feed");
    });
  } else {
    group("marketplace-search", () => {
    const search = get("/api/v1/marketplace/search?q=shirt&page=1&size=20");
    trendSearch.add(search.timings.duration);
    expectOk(search, "marketplace-search");
    });
  }

  sleep(sleepSeconds);
}
