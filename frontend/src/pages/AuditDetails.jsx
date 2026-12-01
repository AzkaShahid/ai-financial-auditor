import { useCallback, useState } from "react";

import { Link, useParams } from "react-router-dom";

import {
  ArrowLeft,
  BrainCircuit,
  LoaderCircle,
  ShieldAlert,
  ClipboardCheck,
} from "lucide-react";

import toast from "react-hot-toast";

import {
  getAssessment,
  getReviewHistory,
  submitReview,
  generateNarrative,
  getErrorMessage,
} from "../api/auditApi";

import useApiData from "../hooks/useApiData";

import PageState from "../components/PageState";
import RiskBadge from "../components/RiskBadge";

import {
  formatMoney,
  formatDate,
  formatLabel,
} from "../utils/formatters";

const riskColors = {
  Low: "#10b981",
  Medium: "#eab308",
  High: "#f97316",
  Critical: "#ef4444",
};

function RiskGauge({ score, level }) {
  const circumference = 2 * Math.PI * 54;

  return (
    <div className="flex flex-col items-center">
      <svg viewBox="0 0 140 140" className="w-40">
        <circle
          cx="70"
          cy="70"
          r="54"
          fill="none"
          stroke="#e2e8f0"
          strokeWidth="11"
        />

        <circle
          cx="70"
          cy="70"
          r="54"
          fill="none"
          stroke={riskColors[level]}
          strokeWidth="11"
          strokeLinecap="round"
          strokeDasharray={circumference}
          strokeDashoffset={
            circumference * (1 - score / 100)
          }
          transform="rotate(-90 70 70)"
        />

        <text
          x="70"
          y="73"
          textAnchor="middle"
          fontSize="34"
          fontWeight="bold"
          fill="#0f172a"
        >
          {score}
        </text>

        <text
          x="70"
          y="92"
          textAnchor="middle"
          fontSize="11"
          fill="#64748b"
        >
          out of 100
        </text>
      </svg>

      <RiskBadge value={level} />
    </div>
  );
}

export default function AuditDetails() {
  const { id } = useParams();

  const fetchDetails = useCallback(async () => {
    const [assessment, history] = await Promise.all([
      getAssessment(id),
      getReviewHistory(id),
    ]);

    return { assessment, history };
  }, [id]);

  const { data, loading, error, refresh } =
    useApiData(fetchDetails);

  const [narrative, setNarrative] = useState(null);
  const [generating, setGenerating] = useState(false);
  const [submitting, setSubmitting] = useState(false);

  const [review, setReview] = useState({
    reviewer: "",
    decision: "RESOLVED",
    comments: "",
  });

  async function handleNarrative() {
    setGenerating(true);

    try {
      setNarrative(await generateNarrative(id));
    } catch (error) {
      toast.error(getErrorMessage(error));
    } finally {
      setGenerating(false);
    }
  }

  async function handleReview(event) {
    event.preventDefault();

    if (
      review.reviewer.trim().length < 2 ||
      review.comments.trim().length < 10
    ) {
      toast.error("Enter a reviewer and meaningful comments.");
      return;
    }

    setSubmitting(true);

    try {
      await submitReview(id, review);

      toast.success("Review decision recorded.");

      setReview((previous) => ({
        ...previous,
        comments: "",
      }));

      refresh();
    } catch (error) {
      toast.error(getErrorMessage(error));
    } finally {
      setSubmitting(false);
    }
  }

  if (loading || error || !data) {
    return (
      <PageState
        loading={loading}
        error={error}
        retry={refresh}
      />
    );
  }

  const { assessment, history } = data;
  const report = assessment.report;

  const risk = report.risk_assessment;
  const exposure = report.financial_exposure;
  const anomaly = report.anomaly_detection;
  const policy = report.policy_assessment;

  const canReview = ["PENDING", "ESCALATED"].includes(
    assessment.review_status
  );

  return (
    <div className="space-y-6">
      <Link
        to="/audits"
        className="inline-flex items-center gap-2
          text-sm text-slate-500 hover:text-blue-600"
      >
        <ArrowLeft size={17} />
        Back to audit records
      </Link>

      <div className="flex flex-wrap items-center
        justify-between gap-3">
        <div>
          <p className="muted">
            Assessment #{assessment.assessment_id}
          </p>

          <h1 className="mt-1 text-3xl font-bold">
            {report.invoice_id || "Unverified invoice"}
          </h1>

          <p className="muted mt-1">{report.vendor}</p>
        </div>

        <RiskBadge value={assessment.review_status} />
      </div>

      <div className="grid gap-5 lg:grid-cols-3">
        <section className="panel">
          <h2 className="section-title">Risk score</h2>

          <RiskGauge
            score={assessment.risk_score}
            level={assessment.risk_level}
          />

          <p className="muted mt-4 text-center">
            {formatLabel(risk.recommended_action)}
          </p>
        </section>

        <section className="panel space-y-4">
          <h2 className="section-title">Invoice overview</h2>

          <div>
            <p className="muted">Declared total</p>

            <p className="text-2xl font-bold">
              {formatMoney(
                report.invoice_total,
                report.currency
              )}
            </p>
          </div>

          <div>
            <p className="muted">Arithmetic overpayment</p>

            <p className="text-xl font-bold text-red-600">
              {formatMoney(
                exposure.arithmetic_overpayment,
                report.currency
              )}
            </p>
          </div>

          <div>
            <p className="muted">Arithmetic underpayment</p>

            <p className="font-semibold">
              {formatMoney(
                exposure.arithmetic_underpayment,
                report.currency
              )}
            </p>
          </div>

          {report.is_duplicate && (
            <p className="rounded-lg bg-red-50 p-3
              text-xs text-red-700">
              Duplicate invoice — excluded from
              unique arithmetic exposure.
            </p>
          )}

          {exposure.quantity_exposure_pending && (
            <p className="rounded-lg bg-amber-50 p-3
              text-xs text-amber-800">
              Quantity-related exposure requires
              additional calculation.
            </p>
          )}
        </section>

        <section className="panel space-y-4">
          <h2 className="section-title">
            Anomaly detection
          </h2>

          <p className="text-lg font-bold">
            {formatLabel(anomaly?.status || "Not evaluated")}
          </p>

          <div>
            <p className="muted">Isolation Forest score</p>

            <p className="font-semibold">
              {anomaly?.decision_score ?? "—"}
            </p>
          </div>

          <div>
            <p className="muted">Vendor amount ratio</p>

            <p className="font-semibold">
              {anomaly?.vendor_amount_ratio != null
                ? `${anomaly.vendor_amount_ratio}x`
                : "—"}
            </p>
          </div>

          {(anomaly?.signals || []).map((signal, index) => (
            <p key={index} className="text-sm text-amber-700">
              {signal}
            </p>
          ))}

          <p className="muted">
            An anomaly is not proof of fraud.
          </p>
        </section>
      </div>

      <section className="panel space-y-5">
        <h2 className="section-title">
          Explainable risk factors
        </h2>

        {risk.risk_factors.length === 0 && (
          <p className="muted">No risk factors identified.</p>
        )}

        {risk.risk_factors.map((factor) => (
          <div key={factor.factor}>
            <div className="mb-2 flex justify-between gap-3">
              <p className="font-medium text-sm">
                {formatLabel(factor.factor)}
              </p>

              <span className="font-semibold text-orange-600">
                +{factor.points}
              </span>
            </div>

            <div className="h-2 rounded-full bg-slate-100">
              <div
                className="h-full rounded-full bg-orange-500"
                style={{
                  width: `${Math.min(factor.points, 100)}%`,
                }}
              />
            </div>

            <p className="muted mt-2">{factor.description}</p>
          </div>
        ))}

        <p className="muted">
          Raw score: {risk.raw_score} · Final score:
          {" "}{risk.score} · Scoring version:
          {" "}{risk.scoring_version}
        </p>

        <p className="text-xs text-slate-500">
          The final score is capped at 100 and may be
          raised to preserve existing severity decisions.
        </p>
      </section>

      <section className="panel space-y-4">
        <h2 className="section-title">
          Financial and reconciliation findings
        </h2>

        {!report.financial_findings?.length && (
          <p className="muted">
            No financial findings recorded.
          </p>
        )}

        {(report.financial_findings || []).map(
          (finding, index) => (
            <div
              key={index}
              className="rounded-lg border border-slate-200 p-4"
            >
              <div className="flex items-center gap-2">
                <ShieldAlert
                  size={17}
                  className="text-orange-500"
                />

                <p className="flex-1 font-semibold text-sm">
                  {formatLabel(finding.type)}
                </p>

                <RiskBadge value={finding.severity} />
              </div>

              <p className="muted mt-2">
                {finding.description}
              </p>

              {finding.expected != null && (
                <div className="mt-3 grid grid-cols-3 gap-2
                  rounded-lg bg-slate-50 p-3 text-sm">
                  {["expected", "actual", "difference"].map(
                    (key) => (
                      <div key={key}>
                        <p className="muted">
                          {formatLabel(key)}
                        </p>

                        <p className="font-semibold">
                          {finding[key] ?? "—"}
                        </p>
                      </div>
                    )
                  )}
                </div>
              )}
            </div>
          )
        )}
      </section>

      <section className="panel space-y-4">
        <h2 className="section-title">Policy compliance</h2>

        <p className="muted">
          {formatLabel(policy?.status || "Not evaluated")}
        </p>

        {(policy?.findings || []).map((finding, index) => (
          <div
            key={index}
            className="rounded-lg border border-slate-200 p-4"
          >
            <p className="font-semibold text-blue-700">
              {finding.policy_id}
            </p>

            <p className="mt-2 text-sm">
              {finding.explanation}
            </p>

            <blockquote className="mt-3 border-l-2
              border-blue-400 bg-slate-50 p-3
              text-sm text-slate-600">
              {finding.policy_text}
            </blockquote>

            <p className="muted mt-3">
              Source: {finding.policy_source}
            </p>

            <p className="muted">
              Decision source:
              {" "}{formatLabel(finding.decision_source)}
            </p>

            <p className="mt-3 text-sm font-medium">
              Action: {finding.recommended_action}
            </p>
          </div>
        ))}

        {(policy?.warnings || []).map((warning, index) => (
          <p key={index} className="text-sm text-amber-700">
            {warning}
          </p>
        ))}

        <details>
          <summary className="cursor-pointer text-sm
            font-medium text-blue-600">
            Retrieved policy context
          </summary>

          <div className="mt-3 space-y-2">
            {(policy?.retrieved_policies || []).map((item) => (
              <div
                key={item.policy_id}
                className="rounded bg-slate-50 p-3 text-sm"
              >
                <p className="font-semibold">
                  {item.policy_id} · Similarity {item.similarity}
                </p>

                <p className="muted mt-1">{item.text}</p>
              </div>
            ))}
          </div>
        </details>
      </section>

      <section className="panel space-y-4">
        <div className="flex flex-wrap items-center
          justify-between gap-3">
          <h2 className="section-title">
            AI-generated audit narrative
          </h2>

          <button
            className="primary-btn"
            disabled={generating}
            onClick={handleNarrative}
          >
            {generating ? (
              <LoaderCircle
                size={17}
                className="animate-spin"
              />
            ) : (
              <BrainCircuit size={17} />
            )}

            {generating ? "Generating..." : "Generate narrative"}
          </button>
        </div>

        {narrative ? (
          <div className="space-y-4 rounded-lg bg-slate-50 p-5">
            <p className="text-xs font-semibold text-blue-700">
              {formatLabel(narrative.source)}
              {" · Human verification required"}
            </p>

            <p className="text-sm leading-7">
              {narrative.narrative.executive_summary}
            </p>

            <h3 className="font-semibold">Key concerns</h3>

            <ul className="list-disc space-y-2 pl-5 text-sm">
              {narrative.narrative.key_concerns.map(
                (item, index) => (
                  <li key={index}>{item}</li>
                )
              )}
            </ul>

            <h3 className="font-semibold">
              Recommended actions
            </h3>

            <ul className="list-disc space-y-2 pl-5 text-sm">
              {narrative.narrative.recommended_actions.map(
                (item, index) => (
                  <li key={index}>{item}</li>
                )
              )}
            </ul>
          </div>
        ) : (
          <p className="muted">
            Generate a concise explanation using the local LLM.
          </p>
        )}
      </section>

      <section className="panel space-y-5">
        <div className="flex items-center gap-2">
          <ClipboardCheck className="text-blue-600" />

          <h2 className="section-title">Human review</h2>
        </div>

        {canReview ? (
          <form
            onSubmit={handleReview}
            className="space-y-4"
          >
            <div className="grid gap-4 sm:grid-cols-2">
              <label className="space-y-2 text-sm font-medium">
                <span>Reviewer name</span>

                <input
                  className="field"
                  required
                  maxLength={100}
                  value={review.reviewer}
                  onChange={(event) =>
                    setReview({
                      ...review,
                      reviewer: event.target.value,
                    })
                  }
                />
              </label>

              <label className="space-y-2 text-sm font-medium">
                <span>Decision</span>

                <select
                  className="field"
                  value={review.decision}
                  onChange={(event) =>
                    setReview({
                      ...review,
                      decision: event.target.value,
                    })
                  }
                >
                  <option value="RESOLVED">Resolve concerns</option>

                  {assessment.review_status !== "ESCALATED" && (
                    <option value="ESCALATED">Escalate</option>
                  )}

                  <option value="REJECTED">Reject invoice</option>
                </select>
              </label>
            </div>

            <label className="block space-y-2 text-sm font-medium">
              <span>Review comments</span>

              <textarea
                className="field"
                rows={4}
                required
                minLength={10}
                maxLength={2000}
                placeholder="Explain the evidence and reasoning..."
                value={review.comments}
                onChange={(event) =>
                  setReview({
                    ...review,
                    comments: event.target.value,
                  })
                }
              />
            </label>

            <p className="muted">
              Review decisions do not authorize payment
              or change the original audit findings.
            </p>

            <button
              className="primary-btn"
              disabled={submitting}
              type="submit"
            >
              {submitting ? "Saving..." : "Submit review"}
            </button>
          </form>
        ) : (
          <p className="muted">
            This assessment is not currently open for review.
          </p>
        )}

        <div className="border-t border-slate-200 pt-5">
          <h3 className="font-semibold">Review history</h3>

          {!history.length && (
            <p className="muted mt-3">
              No human decisions recorded.
            </p>
          )}

          {history.map((item) => (
            <div
              key={item.review_id}
              className="mt-4 rounded-lg bg-slate-50 p-4"
            >
              <div className="flex items-center justify-between">
                <p className="font-semibold">{item.reviewer}</p>

                <RiskBadge value={item.decision} />
              </div>

              <p className="muted mt-1">
                {formatDate(item.created_at)}
              </p>

              <p className="mt-3 text-sm">{item.comments}</p>

              <p className="muted mt-2">
                Previous status: {formatLabel(item.previous_status)}
              </p>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
}