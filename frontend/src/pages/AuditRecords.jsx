import { useMemo, useState } from "react";

import { Search, RefreshCw } from "lucide-react";

import { getAssessments } from "../api/auditApi";

import useApiData from "../hooks/useApiData";

import PageState from "../components/PageState";
import AssessmentTable from "../components/AssessmentTable";

export default function AuditRecords() {
  const { data, loading, error, refresh } =
    useApiData(getAssessments);

  const [search, setSearch] = useState("");
  const [risk, setRisk] = useState("");
  const [review, setReview] = useState("");

  const records = useMemo(() => {
    const query = search.trim().toLowerCase();

    return (data || []).filter((record) => {
      const report = record.report;

      const searchable = [
        report.invoice_id,
        report.vendor,
        record.assessment_id,
      ]
        .join(" ")
        .toLowerCase();

      return (
        searchable.includes(query) &&
        (!risk || record.risk_level === risk) &&
        (!review || record.review_status === review)
      );
    });
  }, [data, search, risk, review]);

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">
          Audit Records
        </h1>

        <p className="muted mt-2">
          Search and investigate financial assessments.
        </p>
      </div>

      <section className="panel">
        <div className="mb-5 flex flex-wrap gap-3">
          <div className="relative min-w-52 flex-1">
            <Search
              size={18}
              className="absolute left-3 top-3 text-slate-400"
            />

            <input
              className="field pl-10"
              placeholder="Search invoice or vendor..."
              value={search}
              onChange={(event) => setSearch(event.target.value)}
            />
          </div>

          <select
            className="field w-auto"
            value={risk}
            onChange={(event) => setRisk(event.target.value)}
          >
            <option value="">All risk levels</option>

            {["Low", "Medium", "High", "Critical"].map(
              (level) => (
                <option key={level}>{level}</option>
              )
            )}
          </select>

          <select
            className="field w-auto"
            value={review}
            onChange={(event) => setReview(event.target.value)}
          >
            <option value="">All review statuses</option>
            <option value="PENDING">Pending</option>
            <option value="ESCALATED">Escalated</option>
            <option value="RESOLVED">Resolved</option>
            <option value="REJECTED">Rejected</option>
            <option value="NOT_REQUIRED">Not required</option>
          </select>

          <button
            className="secondary-btn"
            onClick={refresh}
            aria-label="Refresh records"
          >
            <RefreshCw size={17} />
          </button>
        </div>

        {loading || error ? (
          <PageState
            loading={loading}
            error={error}
            retry={refresh}
          />
        ) : (
          <>
            <p className="muted mb-4">
              Showing {records.length} of {data?.length || 0}
              {" "}loaded assessments
            </p>

            <AssessmentTable records={records} />
          </>
        )}
      </section>
    </div>
  );
}