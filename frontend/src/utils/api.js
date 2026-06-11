// Fetch wrappers for the Tracera API. All paths are relative /api so the Vite
// dev server proxies them to the FastAPI backend on port 8006.

async function request(path, options = {}) {
  const res = await fetch(`/api${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) {
    let detail = `${res.status} ${res.statusText}`;
    try {
      const body = await res.json();
      if (body.detail)
        detail =
          typeof body.detail === "string" ? body.detail : JSON.stringify(body.detail);
    } catch (_) {
      /* non-JSON error body */
    }
    throw new Error(detail);
  }
  if (res.status === 204) return null;
  const ct = res.headers.get("content-type") || "";
  return ct.includes("application/json") ? res.json() : res.blob();
}

// Trigger a browser download from a binary endpoint (PDF / Excel).
async function download(path, filename, options = {}) {
  const res = await fetch(`/api${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) throw new Error(`${res.status} ${res.statusText}`);
  const blob = await res.blob();
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  URL.revokeObjectURL(url);
}

export const api = {
  health: () => request("/health"),

  // Companies
  listCompanies: () => request("/companies"),
  createCompany: (data) =>
    request("/companies", { method: "POST", body: JSON.stringify(data) }),
  getCompany: (id) => request(`/companies/${id}`),

  // Products
  listProducts: (companyId) => request(`/companies/${companyId}/products`),
  createProduct: (companyId, data) =>
    request(`/companies/${companyId}/products`, {
      method: "POST",
      body: JSON.stringify(data),
    }),
  getProduct: (id) => request(`/products/${id}`),
  updateProduct: (id, data) =>
    request(`/products/${id}`, { method: "PUT", body: JSON.stringify(data) }),
  deleteProduct: (id) => request(`/products/${id}`, { method: "DELETE" }),

  // Stages
  listStages: (productId) => request(`/products/${productId}/stages`),
  addStage: (productId, data) =>
    request(`/products/${productId}/stages`, {
      method: "POST",
      body: JSON.stringify(data),
    }),
  updateStage: (stageId, data) =>
    request(`/stages/${stageId}`, { method: "PUT", body: JSON.stringify(data) }),
  deleteStage: (stageId) => request(`/stages/${stageId}`, { method: "DELETE" }),

  // LCA
  calculate: (productId) =>
    request(`/products/${productId}/calculate`, { method: "POST" }),
  sensitivity: (productId, variation_pct = 0.1) =>
    request(`/products/${productId}/sensitivity`, {
      method: "POST",
      body: JSON.stringify({ variation_pct }),
    }),
  latestResult: (productId) => request(`/products/${productId}/results`),

  // CBAM
  assessCbam: (productId, data) =>
    request(`/products/${productId}/cbam`, { method: "POST", body: JSON.stringify(data) }),
  listCbam: (productId) => request(`/products/${productId}/cbam`),
  cbamBenchmarks: () => request("/cbam/benchmarks"),

  // EPD
  generateEpd: (productId) =>
    request(`/products/${productId}/epd`, { method: "POST" }),
  exportEpdPdf: (productId, filename) =>
    download(`/products/${productId}/epd/export`, filename, { method: "POST" }),

  // Scenarios
  runScenario: (productId, data) =>
    request(`/products/${productId}/scenarios`, {
      method: "POST",
      body: JSON.stringify(data),
    }),
  scenarioStages: (productId) => request(`/products/${productId}/scenarios`),

  // Factors
  listFactors: () => request("/factors"),
  createFactor: (data) =>
    request("/factors", { method: "POST", body: JSON.stringify(data) }),
  updateFactor: (id, data) =>
    request(`/factors/${id}`, { method: "PUT", body: JSON.stringify(data) }),
  deleteFactor: (id) => request(`/factors/${id}`, { method: "DELETE" }),
  searchFactors: (params) => {
    const qs = new URLSearchParams(
      Object.entries(params).filter(([, v]) => v != null && v !== "")
    ).toString();
    return request(`/factors/search?${qs}`);
  },

  // Export
  exportPdf: (productId, filename) =>
    download(`/products/${productId}/export/pdf`, filename, { method: "POST" }),
  exportExcel: (productId, filename) =>
    download(`/products/${productId}/export/excel`, filename, { method: "POST" }),
  exportJson: (productId) => request(`/products/${productId}/export/json`),

  // Dashboard
  dashboard: (companyId) => request(`/dashboard/${companyId}`),
};
