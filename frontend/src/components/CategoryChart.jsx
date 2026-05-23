const CATEGORY_COLORS = {
  "Technical Support": "bg-purple-400",
  "Billing & Payments": "bg-teal-400",
  "IT Support": "bg-blue-400",
  "Account Management": "bg-amber-400",
  "Shipping & Delivery": "bg-coral-400",
  "General Inquiry": "bg-gray-400",
};

function CategoryChart({ data }) {
  if (!data || data.length === 0) {
    return (
      <div className="bg-white rounded-xl border border-gray-100 p-4">
        <p className="text-xs text-gray-400 uppercase tracking-wide mb-3">
          Category breakdown
        </p>
        <p className="text-sm text-gray-400">No data yet. Classify a ticket to begin.</p>
      </div>
    );
  }

  const total = data.reduce((sum, item) => sum + item.count, 0);

  return (
    <div className="bg-white rounded-xl border border-gray-100 p-4">
      <p className="text-xs text-gray-400 uppercase tracking-wide mb-3">
        Category breakdown
      </p>
      <div className="flex flex-col gap-2">
        {data.map((item) => {
          const percentage = total > 0 ? Math.round((item.count / total) * 100) : 0;
          const barColor = CATEGORY_COLORS[item.category] || "bg-gray-400";
          return (
            <div key={item.category}>
              <div className="flex justify-between text-xs text-gray-500 mb-1">
                <span>{item.category}</span>
                <span>{percentage}%</span>
              </div>
              <div className="w-full bg-gray-100 rounded-full h-1.5">
                <div
                  className={`${barColor} h-1.5 rounded-full transition-all duration-500`}
                  style={{ width: `${percentage}%` }}
                />
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

export default CategoryChart;