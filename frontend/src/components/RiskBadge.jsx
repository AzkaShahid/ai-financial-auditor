import { formatLabel } from "../utils/formatters";

const styles = {
  Low: "bg-emerald-50 text-emerald-700",
  Medium: "bg-amber-50 text-amber-700",
  High: "bg-orange-50 text-orange-700",
  Critical: "bg-red-50 text-red-700",

  PENDING: "bg-amber-50 text-amber-700",
  ESCALATED: "bg-orange-50 text-orange-700",
  RESOLVED: "bg-emerald-50 text-emerald-700",
  REJECTED: "bg-red-50 text-red-700",
  NOT_REQUIRED: "bg-slate-100 text-slate-600",
};

export default function RiskBadge({ value }) {
  return (
    <span
      className={`inline-flex whitespace-nowrap
        rounded-full px-2.5 py-1 text-xs font-semibold
        ${styles[value] || "bg-slate-100 text-slate-600"}`}
    >
      {formatLabel(value)}
    </span>
  );
}