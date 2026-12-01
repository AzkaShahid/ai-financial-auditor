import { Link } from "react-router-dom";

import {
  BrainCircuit,
  Activity,
  BookOpen,
  ShieldCheck,
} from "lucide-react";

import { getAssessments } from "../api/auditApi";

import useApiData from "../hooks/useApiData";

import StatCard from "../components/StatCard";
import PageState from "../components/PageState";
import AssessmentTable from "../components/AssessmentTable";

export default function AIInsights() {
  const { data, loading, error, refresh } =
    useApiData(getAssessments);

  if (loading || error || !data) {
    return (
      <PageState
        loading={loading}
        error={error}
        retry={refresh}
      />
    );
  }

  const anomalies = data.filter(
    (record) =>
      record.report.anomaly_detection?.is_anomaly === true
  );

  const evaluated = data.filter((record) =>
    ["NORMAL", "ANOMALY"].includes(
      record.report.anomaly_detection?.status
    )
  );

  const policyFindings = data.reduce(
    (total, record) =>
      total +
      (record.report.policy_assessment?.findings?.length || 0),
    0
  );

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold">AI Insights</h1>

        <p className="muted mt-2">
          Machine learning, policy intelligence and
          explainable financial decisions.
        </p>
      </div>

      <div className="grid gap-4 md:grid-cols-3">
        <StatCard
          title="ML evaluations"
          value={evaluated.length}
          description="Isolation Forest assessments"
          icon={Activity}
        />

        <StatCard
          title="Detected anomalies"
          value={anomalies.length}
          description="Unusual financial patterns"
          icon={BrainCircuit}
          color="bg-orange-50 text-orange-600"
        />

        <StatCard
          title="Policy findings"
          value={policyFindings}
          description="Rule-based compliance findings"
          icon={BookOpen}
          color="bg-purple-50 text-purple-600"
        />
      </div>

      <div className="grid gap-4 lg:grid-cols-3">
        {[
          {
            icon: Activity,
            title: "Anomaly detection",
            model: "Isolation Forest",
            description:
              "Evaluates invoice patterns against historical vendor behavior.",
          },
          {
            icon: BookOpen,
            title: "Policy intelligence",
            model: "MiniLM + Business Rules",
            description:
              "Retrieves relevant policy context while deterministic rules control compliance decisions.",
          },
          {
            icon: BrainCircuit,
            title: "AI narratives",
            model: "Local Ollama LLM",
            description:
              "Generates advisory explanations from existing financial audit results.",
          },
        ].map(({ icon: Icon, title, model, description }) => (
          <section key={title} className="panel space-y-3">
            <Icon size={25} className="text-blue-600" />

            <h2 className="section-title">{title}</h2>

            <p className="text-sm font-semibold text-blue-700">
              {model}
            </p>

            <p className="muted">{description}</p>
          </section>
        ))}
      </div>

      <section className="panel">
        <h2 className="section-title mb-4">
          Anomaly investigations
        </h2>

        <AssessmentTable records={anomalies} />
      </section>

      <section className="panel">
        <h2 className="section-title mb-4">
          Generate audit narratives
        </h2>

        <div className="divide-y divide-slate-100">
          {data.map((record) => (
            <div
              key={record.assessment_id}
              className="flex flex-wrap items-center
                justify-between gap-3 py-4"
            >
              <div>
                <p className="font-semibold">
                  {record.report.invoice_id || "Unverified"}
                </p>

                <p className="muted">
                  {record.report.vendor}
                  {" · Assessment #"}{record.assessment_id}
                </p>
              </div>

              <Link
                className="secondary-btn"
                to={`/audits/${record.assessment_id}`}
              >
                <BrainCircuit size={17} />
                View AI analysis
              </Link>
            </div>
          ))}
        </div>
      </section>

      <div className="flex items-start gap-3 rounded-xl
        border border-blue-100 bg-blue-50 p-4">
        <ShieldCheck className="shrink-0 text-blue-600" />

        <p className="text-sm text-blue-800">
          AI-generated narratives are advisory.
          Financial calculations and audit decisions
          remain controlled by deterministic services
          and human review.
        </p>
      </div>
    </div>
  );
}