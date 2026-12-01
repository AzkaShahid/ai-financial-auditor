import { LoaderCircle, AlertCircle } from "lucide-react";

export default function PageState({
  loading,
  error,
  retry,
}) {
  if (loading) {
    return (
      <div className="panel flex min-h-48 items-center
        justify-center gap-3 text-slate-500">
        <LoaderCircle
          className="animate-spin text-blue-600"
        />
        Loading information...
      </div>
    );
  }

  if (error) {
    return (
      <div className="panel space-y-4">
        <div className="flex items-center gap-2
          font-semibold text-red-600">
          <AlertCircle size={20} />
          Unable to load information
        </div>

        <p className="muted">{error}</p>

        {retry && (
          <button
            className="secondary-btn"
            onClick={retry}
          >
            Try again
          </button>
        )}
      </div>
    );
  }

  return null;
}