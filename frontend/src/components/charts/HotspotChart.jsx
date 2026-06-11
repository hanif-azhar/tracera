import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  LabelList,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { stageLabel } from "@/utils/format";

// Hotspot bar chart — each stage's CO2e contribution, sorted, so the dominant
// stage is visually obvious (GUIDELINES §7 LCA Builder).
const COLORS = ["#0891b2", "#0e7490", "#155e75", "#22d3ee", "#06b6d4", "#67e8f9"];

export default function HotspotChart({ breakdown }) {
  const data = [...(breakdown || [])]
    .filter((r) => r.co2e_kgco2e > 0)
    .sort((a, b) => b.co2e_kgco2e - a.co2e_kgco2e)
    .map((r) => ({
      name: r.material || stageLabel(r.stage),
      stage: stageLabel(r.stage),
      co2e: Number(r.co2e_kgco2e.toFixed(3)),
      pct: r.pct_of_total,
    }));

  if (!data.length)
    return <p className="py-10 text-center text-sm text-muted-foreground">No data yet.</p>;

  return (
    <ResponsiveContainer width="100%" height={Math.max(220, data.length * 42)}>
      <BarChart data={data} layout="vertical" margin={{ left: 20, right: 40 }}>
        <CartesianGrid strokeDasharray="3 3" horizontal={false} />
        <XAxis type="number" fontSize={11} />
        <YAxis type="category" dataKey="name" width={140} fontSize={11} />
        <Tooltip
          formatter={(v, _n, p) => [`${v} kgCO₂e (${p.payload.pct.toFixed(1)}%)`, p.payload.stage]}
        />
        <Bar dataKey="co2e" radius={[0, 4, 4, 0]}>
          {data.map((_, i) => (
            <Cell key={i} fill={COLORS[i % COLORS.length]} />
          ))}
          <LabelList
            dataKey="pct"
            position="right"
            formatter={(v) => `${v.toFixed(0)}%`}
            fontSize={10}
          />
        </Bar>
      </BarChart>
    </ResponsiveContainer>
  );
}
