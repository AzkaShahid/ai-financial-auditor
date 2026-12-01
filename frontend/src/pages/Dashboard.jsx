import { Link } from "react-router-dom";

import {
  Files,
  ClipboardCheck,
  Wallet,
  ShieldAlert,
  Upload,
  RefreshCw,
} from "lucide-react";

import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Cell,
  PieChart,
  Pie,
  Legend,
} from "recharts";

import {
  getSummary,
  getAssessments,
} from "../api/auditApi";

import useApiData from "../hooks/useApiData";

import StatCard from "../components/StatCard";
import PageState from "../components/PageState";
import AssessmentTable from "../components/AssessmentTable";

import { formatMoney } from "../utils/formatters";

const riskColors = {
  Low: "#10b981",
  Medium: "#eab308",
  High: "#f97316",
  Critical: "#ef4444",
};

async function fetchDashboard() {
  const [summary, records] = await Promise.all([
    getSummary(),
    getAssessments({ limit: 5 }),
  ]);

  return { summary, records };
}

export default function Dashboard() {
  const { data, loading, error, refresh } =
    useApiData(fetchDashboard);

  if (loading || error || !data) {
    return (
      <PageState
        loading={loading}
        error={error}
        retry={refresh}
      />
    );
  }

  const { summary, records } = data;

  const riskData = Object.entries(
    summary.risk_distribution
  ).map(([name, count]) => ({ name, count }));

  const reviewData = [
    {
      name: "Pending",
      value: summary.pending_reviews,
      color: "#f59e0b",
    },
    {
      name: "Escalated",
      value: summary.escalated_reviews || 0,
      color: "#f97316",
    },
    {
      name: "Resolved",
      value: summary.resolved_reviews || 0,
      color: "#10b981",
    },
    {
      name: "Rejected",
      value: summary.rejected_reviews || 0,
      color: "#ef4444",
    },
    {
      name: "Not required",
      value:
        summary.total_assessments -
        summary.review_required,
      color: "#94a3b8",
    },
  ].filter((item) => item.value > 0);

  const exposureEntries = Object.entries(
    summary.financial_exposure
  );

  const exposureValue =
    exposureEntries.length === 1
      ? formatMoney(
          exposureEntries[0][1].absolute_exposure,
          exposureEntries[0][0]
        )
      : exposureEntries.length === 0
      ? "—"
      : "Multi-currency";

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center
        justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">
            Financial Overview
          </h1>

          <p className="muted mt-2">
            Monitor invoice compliance, financial
            exposure and audit risks.
          </p>
        </div>

        <div className="flex gap-2">
          <button
            className="secondary-btn"
            onClick={refresh}
            aria-label="Refresh dashboard"
          >
            <RefreshCw size={16} />
          </button>

          <Link to="/upload" className="primary-btn">
            <Upload size={17} />
            Upload invoice
          </Link>
        </div>
      </div>

      <div className="grid gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard
          title="Total assessments"
          value={summary.total_assessments}
          description="Processed invoice occurrences"
          icon={Files}
        />

        <StatCard
          title="Pending reviews"
          value={summary.pending_reviews}
          description="Awaiting human investigation"
          icon={ClipboardCheck}
          color="bg-amber-50 text-amber-600"
        />

        <StatCard
          title="Arithmetic exposure"
          value={exposureValue}
          description="Excludes exact duplicate invoices"
          icon={Wallet}
          color="bg-emerald-50 text-emerald-600"
        />

        <StatCard
          title="Critical risk"
          value={summary.risk_distribution.Critical}
          description="Critical audit assessments"
          icon={ShieldAlert}
          color="bg-red-50 text-red-600"
        />
      </div>

      <div className="grid gap-5 xl:grid-cols-2">
        <section className="panel">
          <h2 className="section-title">
            Risk distribution
          </h2>

          <p className="muted mb-5 mt-1">
            Explainable risk classification
          </p>

          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={riskData}>
                <CartesianGrid
                  strokeDasharray="3 3"
                  vertical={false}
                  stroke="#e2e8f0"
                />

                <XAxis
                  dataKey="name"
                  tickLine={false}
                  axisLine={false}
                />

                <YAxis
                  allowDecimals={false}
                  tickLine={false}
                  axisLine={false}
                />

                <Tooltip />

                <Bar
                  dataKey="count"
                  name="Assessments"
                  radius={[6, 6, 0, 0]}
                  maxBarSize={55}
                >
                  {riskData.map((item) => (
                    <Cell
                      key={item.name}
                      fill={riskColors[item.name]}
                    />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </section>

        <section className="panel">
          <h2 className="section-title">Review status</h2>

          <p className="muted mb-5 mt-1">
            Human review workflow distribution
          </p>

          <div className="h-64">
            {reviewData.length ? (
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={reviewData}
                    dataKey="value"
                    nameKey="name"
                    innerRadius={62}
                    outerRadius={92}
                    paddingAngle={3}
                  >
                    {reviewData.map((item) => (
                      <Cell
                        key={item.name}
                        fill={item.color}
                      />
                    ))}
                  </Pie>

                  <Tooltip />
                  <Legend />
                </PieChart>
              </ResponsiveContainer>
            ) : (
              <p className="muted">No assessments yet.</p>
            )}
          </div>
        </section>
      </div>

      <section className="panel">
        <h2 className="section-title">
          Financial exposure breakdown
        </h2>

        <div className="mt-4 grid gap-4 md:grid-cols-3">
          {exposureEntries.map(([currency, values]) => (
            <div
              key={currency}
              className="rounded-lg bg-slate-50 p-4"
            >
              <p className="font-semibold">{currency}</p>

              <p className="muted mt-3">Overpayments</p>
              <p className="text-xl font-bold text-red-600">
                {formatMoney(values.overpayments, currency)}
              </p>

              <p className="muted mt-3">Underpayments</p>
              <p className="text-xl font-bold">
                {formatMoney(values.underpayments, currency)}
              </p>
            </div>
          ))}
        </div>

        <p className="muted mt-4">
          Potential arithmetic discrepancies only.
          Quantity-related exposure is not included.
        </p>
      </section>

      <section className="panel">
        <div className="mb-5 flex items-center justify-between">
          <h2 className="section-title">
            Recent assessments
          </h2>

          <Link
            to="/audits"
            className="text-sm font-semibold text-blue-600"
          >
            View all
          </Link>
        </div>

        <AssessmentTable records={records} />
      </section>
    </div>
  );
}