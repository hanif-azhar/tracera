import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import PageHeader from "@/components/PageHeader";
import { Card, CardContent } from "@/components/ui/card";
import { useApp } from "@/AppContext";
import { api } from "@/utils/api";
import { co2e, dateLabel } from "@/utils/format";

// Saved LCA runs per product. Each calculation persists an LCAResult; this view
// surfaces the latest saved run per product so footprint changes over time are
// visible (GUIDELINES §7 History).
export default function History() {
  const { company } = useApp();
  const navigate = useNavigate();
  const [rows, setRows] = useState([]);
  const [err, setErr] = useState(null);

  useEffect(() => {
    if (!company) return;
    api
      .listProducts(company.id)
      .then(async (products) => {
        const results = await Promise.all(
          products.map(async (p) => {
            try {
              const r = await api.latestResult(p.id);
              return { product: p, result: r };
            } catch {
              return { product: p, result: null };
            }
          })
        );
        setRows(results);
      })
      .catch((e) => setErr(e.message));
  }, [company]);

  const withRuns = rows.filter((r) => r.result);

  return (
    <div>
      <PageHeader title="History" subtitle="Saved LCA runs — track footprint improvement over time." />
      {err && <p className="mb-4 text-sm text-destructive">{err}</p>}

      <Card>
        <CardContent className="p-0">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b text-left text-muted-foreground">
                <th className="px-4 py-2">Product</th>
                <th className="px-4 py-2">Last calculated</th>
                <th className="px-4 py-2 text-right">CO₂e / FU</th>
                <th className="px-4 py-2">Hotspot</th>
                <th className="px-4 py-2">Quality</th>
              </tr>
            </thead>
            <tbody>
              {withRuns.map(({ product, result }) => (
                <tr
                  key={product.id}
                  className="cursor-pointer border-b last:border-0 hover:bg-accent/40"
                  onClick={() => navigate(`/products/${product.id}/lca`)}
                >
                  <td className="px-4 py-2 font-medium">{product.name}</td>
                  <td className="px-4 py-2 text-muted-foreground">{dateLabel(result.calculated_at)}</td>
                  <td className="px-4 py-2 text-right">{co2e(result.total_co2e_kgco2e)}</td>
                  <td className="px-4 py-2 text-muted-foreground">{result.hotspot_stage || "—"}</td>
                  <td className="px-4 py-2">{result.data_quality_grade || "—"}</td>
                </tr>
              ))}
              {withRuns.length === 0 && (
                <tr><td colSpan={5} className="px-4 py-6 text-center text-muted-foreground">
                  No saved runs yet. Calculate an LCA to record one.
                </td></tr>
              )}
            </tbody>
          </table>
        </CardContent>
      </Card>
    </div>
  );
}
