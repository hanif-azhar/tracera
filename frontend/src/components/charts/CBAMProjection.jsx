import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { idr } from "@/utils/format";

// CBAM cost projection — liability over 5 years across 3 carbon-price scenarios
// (GUIDELINES §7 CBAM). The backend supplies `projection.scenarios`.
const COLORS = { 0: "#22d3ee", 1: "#0891b2", 2: "#be123c" };

export default function CBAMProjection({ projection }) {
  if (!projection?.scenarios) return null;

  const labels = Object.keys(projection.scenarios);
  const years = projection.scenarios[labels[0]].map((p) => p.year);

  const data = years.map((year, idx) => {
    const row = { year };
    labels.forEach((label) => {
      row[label] = Math.round(projection.scenarios[label][idx].liability_idr);
    });
    return row;
  });

  return (
    <ResponsiveContainer width="100%" height={280}>
      <LineChart data={data} margin={{ left: 10, right: 20 }}>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis dataKey="year" fontSize={12} />
        <YAxis fontSize={11} tickFormatter={(v) => idr(v)} width={80} />
        <Tooltip formatter={(v) => idr(v)} />
        <Legend wrapperStyle={{ fontSize: 11 }} />
        {labels.map((label, i) => (
          <Line
            key={label}
            type="monotone"
            dataKey={label}
            stroke={COLORS[i] || "#0891b2"}
            strokeWidth={2}
            dot={{ r: 3 }}
          />
        ))}
      </LineChart>
    </ResponsiveContainer>
  );
}
