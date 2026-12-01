export function formatMoney(value, currency = "USD") {
  if (value === null || value === undefined) {
    return "—";
  }

  try {
    return new Intl.NumberFormat("en-US", {
      style: "currency",
      currency,
    }).format(Number(value));
  } catch {
    return `${value} ${currency}`;
  }
}

export function formatDate(value) {
  if (!value) return "—";

  return new Date(value).toLocaleString();
}

export function formatLabel(value) {
  return String(value || "Unknown")
    .replaceAll("_", " ")
    .toLowerCase()
    .replace(/\b\w/g, (letter) =>
      letter.toUpperCase()
    );
}