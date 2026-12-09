const API_BASE = "/api";

export class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

async function request(path, options = {}) {
  const { body, headers, ...rest } = options;

  const response = await fetch(`${API_BASE}${path}`, {
    ...rest,
    credentials: "same-origin",
    headers: {
      Accept: "application/json",
      ...(body !== undefined ? { "Content-Type": "application/json" } : {}),
      ...headers,
    },
    ...(body !== undefined ? { body: JSON.stringify(body) } : {}),
  });

  if (response.status === 204) {
    return null;
  }

  const contentType = response.headers.get("content-type");

  const data = contentType?.includes("application/json") ? await response.json() : null;

  if (!response.ok) {
    throw new ApiError(data?.error || `Request failed (${response.status}).`, response.status);
  }

  return data;
}

export const authApi = {
  register: (credentials) =>
    request("/auth/register", {
      method: "POST",
      body: credentials,
    }),

  login: (credentials) =>
    request("/auth/login", {
      method: "POST",
      body: credentials,
    }),

  logout: () =>
    request("/auth/logout", {
      method: "POST",
    }),

  me: () => request("/auth/me"),
};

export const assetsApi = {
  getAll: () => request("/assets"),

  getById: (id) => request(`/assets/${id}`),

  create: (data) =>
    request("/assets", {
      method: "POST",
      body: data,
    }),

  update: (id, data) =>
    request(`/assets/${id}`, {
      method: "PATCH",
      body: data,
    }),

  remove: (id) =>
    request(`/assets/${id}`, {
      method: "DELETE",
    }),
};

export const maintenanceApi = {
  getAll: () => request("/maintenance"),

  getById: (id) => request(`/maintenance/${id}`),

  getByAsset: (assetId) => request(`/assets/${assetId}/maintenance`),

  create: (assetId, data) =>
    request(`/assets/${assetId}/maintenance`, {
      method: "POST",
      body: data,
    }),

  update: (id, data) =>
    request(`/maintenance/${id}`, {
      method: "PATCH",
      body: data,
    }),

  remove: (id) =>
    request(`/maintenance/${id}`, {
      method: "DELETE",
    }),

  generateRecommendations: (assetId) =>
    request(`/assets/${assetId}/recommendations`, {
      method: "POST",
    }),
};
