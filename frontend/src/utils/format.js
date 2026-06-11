// Formatting helpers. IDR is the primary currency across Tracera (GUIDELINES §11
// note 6 — all CBAM liability shown in IDR primary, EUR secondary).

export function idr(value, { compact = true } = {}) {
  if (value == null || Number.isNaN(value)) return "—";
  if (compact && Math.abs(value) >= 1_000_000) {
    return new Intl.NumberFormat("id-ID", {
      style: "currency",
      currency: "IDR",
      notation: "compact",
      maximumFractionDigits: 1,
    }).format(value);
  }
  return new Intl.NumberFormat("id-ID", {
    style: "currency",
    currency: "IDR",
    maximumFractionDigits: 0,
  }).format(value);
}

export function eur(value, { compact = false } = {}) {
  if (value == null || Number.isNaN(value)) return "—";
  return new Intl.NumberFormat("de-DE", {
    style: "currency",
    currency: "EUR",
    notation: compact ? "compact" : "standard",
    maximumFractionDigits: compact ? 1 : 0,
  }).format(value);
}

// Primary IDR with secondary EUR in parentheses.
export function money(idrValue, eurValue) {
  if (eurValue == null) return idr(idrValue);
  return `${idr(idrValue)} (${eur(eurValue, { compact: true })})`;
}

export function co2e(value, unit = "kgCO₂e") {
  if (value == null || Number.isNaN(value)) return "—";
  return `${new Intl.NumberFormat("en-US", { maximumFractionDigits: 2 }).format(value)} ${unit}`;
}

export function tonnes(value) {
  if (value == null || Number.isNaN(value)) return "—";
  return `${new Intl.NumberFormat("en-US", { maximumFractionDigits: 0 }).format(value)} t`;
}

export function pct(value, digits = 1) {
  if (value == null || Number.isNaN(value)) return "—";
  return `${value.toFixed(digits)}%`;
}

export function num(value, digits = 2) {
  if (value == null || Number.isNaN(value)) return "—";
  return new Intl.NumberFormat("en-US", { maximumFractionDigits: digits }).format(value);
}

export function dateLabel(iso) {
  if (!iso) return "—";
  return new Date(iso).toLocaleString("en-GB", {
    day: "2-digit",
    month: "short",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

// Human-friendly EN 15804 stage labels.
const STAGE_LABELS = {
  A1_raw_materials: "A1 · Raw materials",
  A2_transport: "A2 · Transport",
  A3_manufacturing: "A3 · Manufacturing",
  A4_transport_to_site: "A4 · Transport to site",
  B_use: "B · Use",
  C_end_of_life: "C · End of life",
};

export function stageLabel(name) {
  return STAGE_LABELS[name] || name;
}
