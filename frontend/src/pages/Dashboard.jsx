import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { Package, Footprints, Landmark, AlertTriangle, Gauge } from "lucide-react";
import PageHeader from "@/components/PageHeader";
import KpiCard from "@/components/KpiCard";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { useApp } from "@/AppContext";
import { api } from "@/utils/api";
import { co2e, idr, eur, stageLabel } from "@/utils/format";

const PIE_COLORS = ["#0891b2", "#0e7490", "#155e75", "#22d3ee", "#06b6d4", "#67e8f9"];

export default function Dashboard() {
  const { company } = useApp();
  const navigate = useNavigate();
  const [data, setData] = useState(null);
  const [err, setErr] = useState(null);

  useEffect(() => {
    if (!company) return;
    api.dashboard(company.id).then(setData).catch((e) => setErr(e.message));
  }, [company]);

  if (err) return <p className="text-destructive">{err}</p>;
  if (!data) return <p className="text-muted-foreground">Loading dashboard…</p>;

  const portfolioData = data.portfolio
    .filter((p) => p.co2e_per_fu > 0)
    .map((p) => ({ name: p.name, co2e: Number(p.co2e_per_fu.toFixed(2)) }));

  return (
    <div>
      <PageHeader
        title="Dashboard"
        subtitle={`${company?.name} · product carbon footprint portfolio`}
      />

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-5">
        <KpiCard label="Products Assessed" value={data.total_products} icon={Package} />
        <KpiCard
          label="Avg Footprint"
          value={co2e(data.avg_footprint_kgco2e)}
          sub="per functional unit"
          icon={Footprints}
          tone="teal"
        />
        <KpiCard
          label="Total CBAM Exposure"
          value={idr(data.total_cbam_idr)}
          sub={eur(data.total_cbam_eur, { compact: true })}
          icon={Landmark}
          tone="red"
        />
        <KpiCard
          label="Above EU Benchmark"
          value={data.products_above_benchmark}
          sub="products"
          icon={AlertTriangle}
          tone={data.products_above_benchmark > 0 ? "red" : "teal"}
        />
        <KpiCard
          label="Avg Data Quality"
          value={Math.round(data.avg_data_quality_score)}
          sub="0–100 score"
          icon={Gauge}
        />
      </div>

      <div className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-2">
        <Card>
          <CardHeader>
            <CardTitle>Product Portfolio Comparison</CardTitle>
          </CardHeader>
          <CardContent>
            {portfolioData.length === 0 ? (
              <p className="text-sm text-muted-foreground">
                No calculated products yet. Add stages and calculate on the LCA Builder.
              </p>
            ) : (
              <ResponsiveContainer width="100%" height={260}>
                <BarChart data={portfolioData}>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} />
                  <XAxis dataKey="name" fontSize={11} />
                  <YAxis fontSize={11} />
                  <Tooltip formatter={(v) => co2e(v)} />
                  <Bar dataKey="co2e" radius={[4, 4, 0, 0]}>
                    {portfolioData.map((_, i) => (
                      <Cell key={i} fill={PIE_COLORS[i % PIE_COLORS.length]} />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Hotspot Stage Distribution</CardTitle>
          </CardHeader>
          <CardContent>
            {data.hotspot_distribution.length === 0 ? (
              <p className="text-sm text-muted-foreground">No hotspot data yet.</p>
            ) : (
              <ResponsiveContainer width="100%" height={260}>
                <PieChart>
                  <Pie
                    data={data.hotspot_distribution.map((h) => ({
                      name: stageLabel(h.stage),
                      value: h.count,
                    }))}
                    dataKey="value"
                    nameKey="name"
                    outerRadius={90}
                    label={(d) => d.name}
                  >
                    {data.hotspot_distribution.map((_, i) => (
                      <Cell key={i} fill={PIE_COLORS[i % PIE_COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            )}
          </CardContent>
        </Card>
      </div>

      <Card className="mt-6">
        <CardHeader>
          <CardTitle>Portfolio</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b text-left text-muted-foreground">
                  <th className="py-2 font-medium">Product</th>
                  <th className="py-2 font-medium">Category</th>
                  <th className="py-2 font-medium">Footprint</th>
                  <th className="py-2 font-medium">Quality</th>
                  <th className="py-2 font-medium">CBAM</th>
                </tr>
              </thead>
              <tbody>
                {data.portfolio.map((p) => (
                  <tr
                    key={p.id}
                    className="cursor-pointer border-b hover:bg-accent/40"
                    onClick={() => navigate(`/products/${p.id}/lca`)}
                  >
                    <td className="py-2 font-medium">{p.name}</td>
                    <td className="py-2 text-muted-foreground">{p.category || "—"}</td>
                    <td className="py-2">{p.co2e_per_fu ? co2e(p.co2e_per_fu) : "—"}</td>
                    <td className="py-2">{p.data_quality_grade || "—"}</td>
                    <td className="py-2">
                      {p.cbam_liability_idr != null
                        ? p.cbam_exempt
                          ? "Exempt"
                          : idr(p.cbam_liability_idr)
                        : "—"}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
