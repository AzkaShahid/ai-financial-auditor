import { useState } from "react";

import { Clock, AlertTriangle, CheckCircle } from "lucide-react";

import { getAssessments } from "../api/auditApi";

import useApiData from "../hooks/useApiData";

import StatCard from "../components/StatCard";
import PageState from "../components/PageState";
import AssessmentTable from "../components/AssessmentTable";

export default function ReviewCenter() {
  const { data, loading, error, refresh } =
    useApiData(getAssessments);

  const [filter, setFilter] = useState("OPEN");

  if (loading || error || !data) {
    return (
      <PageState
        loading={loading}
        error={error}
        retry={refresh}
      />
    );
  }

  const pending = data.filter(
    (record) => record.review_status === "PENDING"
  );

  const escalated = data.filter(
    (record) => record.review_status === "ESCALATED"
  );

  const completed = data.filter((record) =>
    ["RESOLVED", "REJECTED"].includes(record.review_status)
  );

  const records = (
    filter === "OPEN"
      ? [...pending, ...escalated]
      : filter === "COMPLETED"
      ? completed
      : data.filter(
          (record) => record.review_status === filter
        )
  ).sort((a, b) => b.risk_score - a.risk_score);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">Review Center</h1>

        <p className="muted mt-2">
          Prioritize and investigate flagged invoices.
        </p>
      </div>

      <div className="grid gap-4 md:grid-cols-3">
        <StatCard
          title="Pending"
          value={pending.length}
          description="Awaiting review"
          icon={Clock}
          color="bg-amber-50 text-amber-600"
        />

        <StatCard
          title="Escalated"
          value={escalated.length}
          description="Further investigation required"
          icon={AlertTriangle}
          color="bg-orange-50 text-orange-600"
        />

        <StatCard
          title="Completed reviews"
          value={completed.length}
          description="Resolved or rejected"
          icon={CheckCircle}
          color="bg-emerald-50 text-emerald-600"
        />
      </div>

      <section className="panel">
        <div className="mb-5 flex flex-wrap gap-2">
          {[
            ["OPEN", "Open reviews"],
            ["PENDING", "Pending"],
            ["ESCALATED", "Escalated"],
            ["COMPLETED", "Completed"],
          ].map(([value, label]) => (
            <button
              key={value}
              onClick={() => setFilter(value)}
              className={
                filter === value
                  ? "primary-btn"
                  : "secondary-btn"
              }
            >
              {label}
            </button>
          ))}
        </div>

        <p className="muted mb-4">
          Highest-risk assessments are displayed first.
          Based on the latest {data.length} loaded assessments.
        </p>

        <AssessmentTable records={records} />
      </section>
    </div>
  );
}