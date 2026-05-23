function MetricCard({ label, value, delta, deltaPositive }) {
  return (
    <div className="bg-white rounded-xl border border-gray-100 p-4">
      <p className="text-xs text-gray-400 uppercase tracking-wide mb-1">
        {label}
      </p>
      <p className="text-2xl font-medium text-gray-800">{value}</p>
      {delta && (
        <p className={`text-xs mt-1 ${deltaPositive ? "text-green-600" : "text-red-500"}`}>
          {delta}
        </p>
      )}
    </div>
  );
}

export default MetricCard;