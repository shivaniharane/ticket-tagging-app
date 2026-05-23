import { useState, useEffect } from "react";
import { checkHealth, fetchStats, fetchTickets } from "../services/api";
import MetricCard from "./MetricCard";
import CategoryChart from "./CategoryChart";
import ClassifyForm from "./ClassifyForm";

const ALL_CATEGORIES = [
  "Technical Support",
  "Billing & Payments",
  "IT Support",
  "Account Management",
  "Shipping & Delivery",
  "General Inquiry",
];

function Dashboard() {
  const [isLive, setIsLive] = useState(false);
  const [stats, setStats] = useState({
    total: 0,
    high_priority: 0,
    avg_confidence: 0,
    category_counts: [],
  });
  const [recentTickets, setRecentTickets] = useState([]);
  const [categoryData, setCategoryData] = useState(
    ALL_CATEGORIES.map((cat) => ({ category: cat, count: 0 }))
  );

  useEffect(() => {
    async function loadInitialData() {
      try {
        await checkHealth();
        setIsLive(true);

        const [statsData, ticketsData] = await Promise.all([
          fetchStats(),
          fetchTickets(),
        ]);

        setStats(statsData);
        setRecentTickets(ticketsData.slice(0, 4));

        const updatedCategories = ALL_CATEGORIES.map((cat) => {
          const found = statsData.category_counts.find(
            (c) => c.category === cat
          );
          return { category: cat, count: found ? found.count : 0 };
        });
        setCategoryData(updatedCategories);

      } catch {
        setIsLive(false);
      }
    }
    loadInitialData();
  }, []);

  async function handleNewResult(result) {
    try {
      const [statsData, ticketsData] = await Promise.all([
        fetchStats(),
        fetchTickets(),
      ]);

      setStats(statsData);
      setRecentTickets(ticketsData.slice(0, 4));

      const updatedCategories = ALL_CATEGORIES.map((cat) => {
        const found = statsData.category_counts.find(
          (c) => c.category === cat
        );
        return { category: cat, count: found ? found.count : 0 };
      });
      setCategoryData(updatedCategories);

    } catch (err) {
      console.error("Failed to refresh stats:", err);
    }
  }

  const PRIORITY_STYLES = {
    High: "bg-red-50 text-red-600",
    Medium: "bg-amber-50 text-amber-600",
    Low: "bg-green-50 text-green-600",
  };

  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <div className="max-w-5xl mx-auto">

        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 bg-teal-600 rounded-lg flex items-center justify-center">
              <span className="text-white text-sm font-medium">T</span>
            </div>
            <div>
              <h1 className="text-lg font-medium text-gray-800">
                Ticket intelligence
              </h1>
              <p className="text-xs text-gray-400">Powered by GPT-4o-mini</p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <div className={`w-2 h-2 rounded-full ${isLive ? "bg-teal-500" : "bg-gray-300"}`} />
            <span className="text-xs text-gray-500">
              {isLive ? "Backend live" : "Backend offline"}
            </span>
          </div>
        </div>

        <div className="grid grid-cols-4 gap-3 mb-4">
          <MetricCard
            label="Total classified"
            value={stats.total}
            delta={stats.total > 0 ? `${stats.total} all time` : null}
            deltaPositive={true}
          />
          <MetricCard
            label="Avg confidence"
            value={stats.avg_confidence > 0 ? `${stats.avg_confidence}%` : "—"}
            delta={stats.avg_confidence > 80 ? "Good accuracy" : stats.avg_confidence > 0 ? "Needs review" : null}
            deltaPositive={stats.avg_confidence > 80}
          />
          <MetricCard
            label="High priority"
            value={stats.high_priority}
            delta={stats.high_priority > 0 ? "Needs attention" : null}
            deltaPositive={false}
          />
          <MetricCard
            label="Categories"
            value={6}
            delta="All active"
            deltaPositive={true}
          />
        </div>

        <div className="grid grid-cols-2 gap-4 mb-4">
          <CategoryChart data={categoryData} />

          <div className="bg-white rounded-xl border border-gray-100 p-4">
            <p className="text-xs text-gray-400 uppercase tracking-wide mb-3">
              Recent classifications
            </p>
            {recentTickets.length === 0 ? (
              <p className="text-sm text-gray-400">
                No tickets classified yet. Use the form below to begin.
              </p>
            ) : (
              <div className="flex flex-col gap-2">
                {recentTickets.map((ticket) => (
                  <div
                    key={ticket.id}
                    className="flex items-center justify-between py-2 border-b border-gray-50 last:border-0"
                  >
                    <div>
                      <p className="text-sm font-medium text-gray-700">
                        {ticket.category}
                      </p>
                      <p className="text-xs text-gray-400 truncate max-w-xs">
                        {ticket.subject}
                      </p>
                      <p className="text-xs text-gray-300">{ticket.created_at}</p>
                    </div>
                    <div className="flex items-center gap-2">
                      <span className={`text-xs px-2 py-0.5 rounded-full font-medium ${PRIORITY_STYLES[ticket.priority]}`}>
                        {ticket.priority}
                      </span>
                      <span className="text-xs text-gray-400">
                        {ticket.confidence}%
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        <ClassifyForm onResult={handleNewResult} />

      </div>
    </div>
  );
}

export default Dashboard;