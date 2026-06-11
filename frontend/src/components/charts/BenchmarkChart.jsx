import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

// "Your product vs industry average" comparison (GUIDELINES §7 LCA Builder).
export default function BenchmarkChart({ productCo2e, benchmarkCo2e, source }) {
  if (benchmarkCo2e == null)
    return (
      <p className="py-10 text-center text-sm text-muted-foreground">
        No industry benchmark for this category.
      </p>
    );

  const data = [
    { name: "Your product", value: Number((productCo2e || 0).toFixed(2)), fill: "#0891b2" },
    { name: "Industry avg", value: Number(benchmarkCo2e.toFixed(2)), fill: "#94a3b8" },
  ];
  const better = (productCo2e || 0) <= benchmarkCo2e;

  return (
    <div>
      <ResponsiveContainer width="100%" height={220}>
        <BarChart data={data}>
          <CartesianGrid strokeDasharray="3 3" vertical={false} />
          <XAxis dataKey="name" fontSize={12} />
          <YAxis fontSize={11} />
          <Tooltip formatter={(v) => `${v} kgCO₂e`} />
          <Bar dataKey="value" radius={[4, 4, 0, 0]}>
            {data.map((d, i) => (
              <Cell key={i} fill={d.fill} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
      <p className={`mt-2 text-xs ${better ? "text-tracera-600" : "text-destructive"}`}>
        {better
          ? "Below industry average — competitive footprint."
          : "Above industry average — reduction opportunity."}
        {source && <span className="text-muted-foreground"> · {source}</span>}
      </p>
    </div>
  );
}
