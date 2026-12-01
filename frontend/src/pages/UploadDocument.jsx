import { useRef, useState } from "react";

import {
  CloudUpload,
  FileText,
  X,
  LoaderCircle,
  ShieldCheck,
  Plus,
} from "lucide-react";

import toast from "react-hot-toast";

import {
  uploadDocument,
  getErrorMessage,
} from "../api/auditApi";

import AssessmentTable from "../components/AssessmentTable";

import { formatLabel } from "../utils/formatters";

export default function UploadDocument() {
  const inputRef = useRef(null);

  const [file, setFile] = useState(null);
  const [dragging, setDragging] = useState(false);
  const [processing, setProcessing] = useState(false);
  const [result, setResult] = useState(null);
  const [links, setLinks] = useState([]);

  function selectFile(selected) {
    if (!selected || processing) return;

    if (!selected.name.toLowerCase().endsWith(".pdf")) {
      toast.error("Only PDF files are supported.");
      return;
    }

    if (selected.size > 20 * 1024 * 1024) {
      toast.error("Maximum file size is 20 MB.");
      return;
    }

    setFile(selected);
    setResult(null);
  }

  function updateLink(index, field, value) {
    setLinks((previous) =>
      previous.map((item, position) =>
        position === index
          ? { ...item, [field]: value }
          : item
      )
    );
  }

  async function handleUpload() {
    if (!file || processing) return;

    const poLinks = {};

    for (const link of links) {
      const invoice = link.invoice.trim();
      const po = link.po.trim();

      if (!invoice || !po) {
        toast.error("Complete or remove every PO mapping.");
        return;
      }

      if (Object.hasOwn(poLinks, invoice)) {
        toast.error("Duplicate invoice mapping.");
        return;
      }

      poLinks[invoice] = po;
    }

    setProcessing(true);
    setResult(null);

    try {
      const response = await uploadDocument(file, poLinks);

      setResult(response);

      toast.success(
        response.status === "ALREADY_PROCESSED"
          ? "Existing assessment retrieved."
          : "Document processing completed."
      );
    } catch (error) {
      toast.error(getErrorMessage(error));
    } finally {
      setProcessing(false);
    }
  }

  return (
    <div className="mx-auto max-w-5xl space-y-6">
      <div>
        <h1 className="text-3xl font-bold">
          Document Upload
        </h1>

        <p className="muted mt-2">
          Analyze digital, scanned and mixed PDF invoices.
        </p>
      </div>

      <section className="panel space-y-5">
        <h2 className="section-title">
          Upload invoice document
        </h2>

        <input
          ref={inputRef}
          type="file"
          accept=".pdf,application/pdf"
          className="hidden"
          disabled={processing}
          onChange={(event) => {
            selectFile(event.target.files?.[0]);
            event.target.value = "";
          }}
        />

        <div
          onDragOver={(event) => {
            event.preventDefault();
            if (!processing) setDragging(true);
          }}
          onDragLeave={() => setDragging(false)}
          onDrop={(event) => {
            event.preventDefault();
            setDragging(false);
            selectFile(event.dataTransfer.files[0]);
          }}
          className={`rounded-xl border-2 border-dashed
            p-12 text-center transition
            ${
              dragging
                ? "border-blue-500 bg-blue-50"
                : "border-slate-300 bg-slate-50"
            }`}
        >
          <CloudUpload
            size={48}
            className="mx-auto mb-4 text-blue-600"
          />

          <p className="font-semibold">
            Drag and drop your invoice here
          </p>

          <p className="muted mb-5 mt-2">
            PDF only · Maximum 20 MB
          </p>

          <button
            className="primary-btn"
            disabled={processing}
            onClick={() => inputRef.current.click()}
          >
            Browse files
          </button>
        </div>

        {file && (
          <div className="flex items-center gap-3 rounded-lg
            border border-slate-200 p-4">
            <FileText className="text-blue-600" />

            <div className="min-w-0 flex-1">
              <p className="truncate font-medium">
                {file.name}
              </p>

              <p className="muted">
                {(file.size / 1024).toFixed(1)} KB
              </p>
            </div>

            <button
              disabled={processing}
              onClick={() => {
                setFile(null);
                setResult(null);
              }}
              aria-label="Remove file"
            >
              <X size={18} />
            </button>
          </div>
        )}

        <div className="space-y-3 border-t border-slate-200 pt-5">
          <h3 className="font-semibold">
            Confirmed purchase order links
          </h3>

          <p className="muted">
            Optional. Supply only independently confirmed
            invoice-to-PO mappings.
          </p>

          {links.map((link, index) => (
            <div
              key={index}
              className="flex flex-wrap items-center gap-2"
            >
              <input
                className="field flex-1"
                placeholder="Invoice ID"
                value={link.invoice}
                disabled={processing}
                onChange={(event) =>
                  updateLink(index, "invoice", event.target.value)
                }
              />

              <input
                className="field flex-1"
                placeholder="Purchase order number"
                value={link.po}
                disabled={processing}
                onChange={(event) =>
                  updateLink(index, "po", event.target.value)
                }
              />

              <button
                disabled={processing}
                onClick={() =>
                  setLinks((previous) =>
                    previous.filter((_, i) => i !== index)
                  )
                }
                aria-label="Remove mapping"
              >
                <X size={18} />
              </button>
            </div>
          ))}

          <button
            className="secondary-btn"
            disabled={processing}
            onClick={() =>
              setLinks((previous) => [
                ...previous,
                { invoice: "", po: "" },
              ])
            }
          >
            <Plus size={16} />
            Add PO mapping
          </button>
        </div>

        <button
          className="primary-btn w-full"
          disabled={!file || processing}
          onClick={handleUpload}
        >
          {processing ? (
            <>
              <LoaderCircle
                size={18}
                className="animate-spin"
              />
              Processing document...
            </>
          ) : (
            <>
              <ShieldCheck size={18} />
              Run financial audit
            </>
          )}
        </button>

        {processing && (
          <div className="rounded-lg bg-blue-50 p-4
            text-sm text-blue-800">
            Running document extraction, reconciliation,
            anomaly detection and risk assessment.
            Local AI processing may take several minutes.
          </div>
        )}
      </section>

      {result && (
        <section className="panel space-y-4">
          <h2 className="section-title">
            Audit results
          </h2>

          <p className="font-medium text-blue-700">
            {formatLabel(result.status)}
          </p>

          {(result.document_warnings || []).map(
            (warning, index) => (
              <p
                key={index}
                className="rounded bg-amber-50 p-3
                  text-sm text-amber-800"
              >
                {warning}
              </p>
            )
          )}

          <AssessmentTable
            records={result.assessments || []}
          />
        </section>
      )}
    </div>
  );
}