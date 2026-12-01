import { Link } from "react-router-dom";
import { ArrowUpRight, Files } from "lucide-react";

import RiskBadge from "./RiskBadge";

import {
  formatMoney,
  formatDate,
} from "../utils/formatters";

export default function AssessmentTable({ records }) {
  if (!records.length) {
    return (
      <div className="py-16 text-center">
        <Files
          size={32}
          className="mx-auto mb-3 text-slate-300"
        />

        <p className="font-medium">
          No assessments found
        </p>

        <p className="muted mt-1">
          Upload a document or change your filters.
        </p>
      </div>
    );
  }

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-left text-sm">
        <thead className="bg-slate-50 text-xs
          uppercase text-slate-500">
          <tr>
            {[
              "Invoice",
              "Vendor",
              "Amount",
              "Score",
              "Risk",
              "Review",
              "Created",
              "",
            ].map((heading, index) => (
              <th
                key={index}
                className="whitespace-nowrap px-4 py-3"
              >
                {heading}
              </th>
            ))}
          </tr>
        </thead>

        <tbody className="divide-y divide-slate-100">
          {records.map((record) => {
            const report = record.report;

            return (
              <tr
                key={record.assessment_id}
                className="hover:bg-slate-50"
              >
                <td className="px-4 py-4">
                  <p className="font-semibold">
                    {report.invoice_id || "Unverified"}
                  </p>

                  <p className="text-xs text-slate-400">
                    Assessment #{record.assessment_id}
                  </p>

                  {report.is_duplicate && (
                    <span className="text-xs text-red-600">
                      Duplicate
                    </span>
                  )}
                </td>

                <td className="px-4 py-4">
                  {report.vendor || "Unknown"}
                </td>

                <td className="whitespace-nowrap px-4 py-4">
                  {formatMoney(
                    report.invoice_total,
                    report.currency
                  )}
                </td>

                <td className="px-4 py-4 font-semibold">
                  {record.risk_score}/100
                </td>

                <td className="px-4 py-4">
                  <RiskBadge value={record.risk_level} />
                </td>

                <td className="px-4 py-4">
                  <RiskBadge value={record.review_status} />
                </td>

                <td className="whitespace-nowrap px-4 py-4
                  text-xs text-slate-500">
                  {formatDate(record.created_at)}
                </td>

                <td className="px-4 py-4">
                  <Link
                    to={`/audits/${record.assessment_id}`}
                    className="text-blue-600"
                    aria-label={`View assessment ${record.assessment_id}`}
                  >
                    <ArrowUpRight size={19} />
                  </Link>
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}