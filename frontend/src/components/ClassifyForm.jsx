import { useState } from "react";
import { classifyTicket } from "../services/api";

const EXAMPLE_TICKETS = [
  {
    label: "Login issue",
    customer_name: "Sarah Johnson",
    customer_email: "sarah@email.com",
    subject: "Cannot login after password reset",
    description: "I reset my password yesterday but I am still unable to log in. The system says my credentials are invalid. I have tried 3 times and my account seems locked.",
  },
  {
    label: "Payment failed",
    customer_name: "Mark Thompson",
    customer_email: "mark@email.com",
    subject: "Charged twice for my subscription",
    description: "I noticed two charges of $49.99 on my credit card statement this month. I only have one account and did not make two purchases. Please refund the duplicate charge.",
  },
  {
    label: "VPN issue",
    customer_name: "Anna Rivera",
    customer_email: "anna@email.com",
    subject: "Cannot connect to VPN from home",
    description: "Since yesterday I am unable to connect to the company VPN from my home laptop. I get an authentication timeout error every time I try.",
  },
  {
    label: "Order delay",
    customer_name: "James Kim",
    customer_email: "james@email.com",
    subject: "My order has not arrived after 2 weeks",
    description: "I placed order #88421 two weeks ago and it still has not arrived. The tracking page shows it has been stuck in transit for 10 days with no updates.",
  },
];

const PRIORITY_STYLES = {
  High: "bg-red-50 text-red-700 border border-red-200",
  Medium: "bg-amber-50 text-amber-700 border border-amber-200",
  Low: "bg-green-50 text-green-700 border border-green-200",
};

const CATEGORY_STYLES = {
  "Technical Support": "bg-purple-50 text-purple-700",
  "Billing & Payments": "bg-teal-50 text-teal-700",
  "IT Support": "bg-blue-50 text-blue-700",
  "Account Management": "bg-amber-50 text-amber-700",
  "Shipping & Delivery": "bg-orange-50 text-orange-700",
  "General Inquiry": "bg-gray-50 text-gray-700",
};

function ClassifyForm({ onResult }) {
  const [formData, setFormData] = useState({
    customer_name: "",
    customer_email: "",
    subject: "",
    description: "",
  });
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  function handleChange(e) {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  }

  function loadExample(example) {
    const { label, ...ticketData } = example;
    setFormData(ticketData);
    setResult(null);
    setError(null);
  }

  async function handleSubmit() {
    if (!formData.subject || !formData.description) {
      setError("Please fill in at least the subject and description.");
      return;
    }

    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const data = await classifyTicket(formData);
      setResult(data);
      onResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  function handleClear() {
    setFormData({ customer_name: "", customer_email: "", subject: "", description: "" });
    setResult(null);
    setError(null);
  }

  return (
    <div className="bg-white rounded-xl border border-gray-100 p-4">
      <p className="text-xs text-gray-400 uppercase tracking-wide mb-3">
        Classify a new ticket
      </p>

      <div className="flex flex-wrap gap-2 mb-3">
        {EXAMPLE_TICKETS.map((ex) => (
          <button
            key={ex.label}
            onClick={() => loadExample(ex)}
            className="text-xs px-3 py-1 rounded-full border border-gray-200 text-gray-500 hover:bg-gray-50"
          >
            {ex.label}
          </button>
        ))}
      </div>

      <div className="grid grid-cols-2 gap-2 mb-2">
        <input
          name="customer_name"
          value={formData.customer_name}
          onChange={handleChange}
          placeholder="Customer name"
          className="border border-gray-200 rounded-lg px-3 py-2 text-sm text-gray-700 focus:outline-none focus:border-blue-300"
        />
        <input
          name="customer_email"
          value={formData.customer_email}
          onChange={handleChange}
          placeholder="Customer email"
          className="border border-gray-200 rounded-lg px-3 py-2 text-sm text-gray-700 focus:outline-none focus:border-blue-300"
        />
      </div>

      <input
        name="subject"
        value={formData.subject}
        onChange={handleChange}
        placeholder="Ticket subject *"
        className="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm text-gray-700 focus:outline-none focus:border-blue-300 mb-2"
      />

      <textarea
        name="description"
        value={formData.description}
        onChange={handleChange}
        placeholder="Ticket description *"
        rows={3}
        className="w-full border border-gray-200 rounded-lg px-3 py-2 text-sm text-gray-700 focus:outline-none focus:border-blue-300 mb-3 resize-none"
      />

      {error && (
        <div className="bg-red-50 border border-red-200 text-red-600 text-xs rounded-lg px-3 py-2 mb-3">
          {error}
        </div>
      )}

      <div className="flex gap-2 mb-4">
        <button
          onClick={handleClear}
          className="px-4 py-2 text-sm border border-gray-200 rounded-lg text-gray-500 hover:bg-gray-50"
        >
          Clear
        </button>
        <button
          onClick={handleSubmit}
          disabled={loading}
          className="flex-1 py-2 text-sm bg-teal-600 text-white rounded-lg hover:bg-teal-700 disabled:opacity-50 disabled:cursor-not-allowed font-medium"
        >
          {loading ? "Classifying..." : "Classify ticket"}
        </button>
      </div>

      {result && (
        <div className="border-t border-gray-100 pt-4 flex flex-col gap-3">
          <div className="flex items-center justify-between">
            <span className={`text-sm font-medium px-3 py-1 rounded-full ${CATEGORY_STYLES[result.category] || "bg-gray-50 text-gray-700"}`}>
              {result.category}
            </span>
            <div className="flex items-center gap-2">
              <span className={`text-xs px-2 py-1 rounded-full font-medium ${PRIORITY_STYLES[result.priority] || ""}`}>
                {result.priority} priority
              </span>
              <span className="text-xs text-gray-400">
                {result.confidence}% confidence
              </span>
            </div>
          </div>

          <div className="bg-gray-50 rounded-lg px-3 py-2">
            <p className="text-xs text-gray-400 mb-1">AI reasoning</p>
            <p className="text-sm text-gray-600 leading-relaxed">{result.reasoning}</p>
          </div>

          <div>
            <p className="text-xs text-gray-400 mb-2">Assigned to</p>
            <span className="text-sm font-medium text-gray-700">{result.assigned_team}</span>
          </div>

          <div>
            <p className="text-xs text-gray-400 mb-2">Alternatives considered</p>
            <div className="flex flex-col gap-1.5">
              {result.alternatives.map((alt) => (
                <div key={alt.category} className="flex items-center gap-2">
                  <span className="text-xs text-gray-500 w-36 shrink-0">{alt.category}</span>
                  <div className="flex-1 bg-gray-100 rounded-full h-1.5">
                    <div
                      className="bg-gray-300 h-1.5 rounded-full"
                      style={{ width: `${alt.confidence}%` }}
                    />
                  </div>
                  <span className="text-xs text-gray-400 w-8 text-right">{alt.confidence}%</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default ClassifyForm;