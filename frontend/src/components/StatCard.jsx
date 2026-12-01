export default function StatCard({
  title,
  value,
  description,
  icon: Icon,
  color = "bg-blue-50 text-blue-600",
}) {
  return (
    <div className="panel">
      <div className="flex items-start justify-between">
        <p className="muted font-medium">{title}</p>

        <div className={`rounded-lg p-2.5 ${color}`}>
          <Icon size={19} />
        </div>
      </div>

      <p className="mt-3 text-3xl font-bold tracking-tight">
        {value}
      </p>

      <p className="mt-2 text-xs text-slate-500">
        {description}
      </p>
    </div>
  );
}