import http from "k6/http";
import { check } from "k6";

export function baseUrl() {
  return __ENV.BASE_URL || "http://host.docker.internal:8000";
}

function defaultHeaders() {
  const headers = {};
  const hostHeader = __ENV.HOST_HEADER || "localhost";
  if (hostHeader) {
    headers.Host = hostHeader;
  }
  return headers;
}

export function jsonHeaders(extra = {}) {
  return {
    "Content-Type": "application/json",
    ...defaultHeaders(),
    ...extra,
  };
}

export function ingestionHeaders() {
  const token = __ENV.INGESTION_ADMIN_TOKEN;
  if (!token) {
    return {};
  }
  return { "X-Ingestion-Admin-Token": token };
}

export function get(path, params = {}) {
  const headers = {
    ...defaultHeaders(),
    ...(params.headers || {}),
  };
  return http.get(`${baseUrl()}${path}`, { ...params, headers });
}

export function post(path, body, params = {}) {
  const headers = {
    ...defaultHeaders(),
    ...(params.headers || {}),
  };
  return http.post(`${baseUrl()}${path}`, JSON.stringify(body), { ...params, headers });
}

export function expectOk(response, name) {
  return check(response, {
    [`${name}: status is 200`]: (r) => r.status === 200,
  });
}

export function expectStatusIn(response, name, statuses) {
  const label = statuses.join("/");
  return check(response, {
    [`${name}: status in ${label}`]: (r) => statuses.includes(r.status),
  });
}

export function expectAcceptedOrOk(response, name) {
  return check(response, {
    [`${name}: status is 200/202`]: (r) => r.status === 200 || r.status === 202,
  });
}
