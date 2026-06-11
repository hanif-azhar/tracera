import { useEffect, useState } from "react";
import { Landmark, Calculator } from "lucide-react";
import PageHeader from "@/components/PageHeader";
import KpiCard from "@/components/KpiCard";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Badge } from "@/components/ui/badge";
import CBAMProjection from "@/components/charts/CBAMProjection";
import { useApp } from "@/AppContext";
import { api } from "@/utils/api";
import { co2e, idr, eur, num, pct } from "@/utils/format";

export default function CBAMCalculator() {
  const { company } = useApp();
  const [products, setProducts] = useState([]);
  const [productId, setProductId] = useState("");
  const [form, setForm] = useState({ export_volume_tonnes: 10000, eu_carbon_price_eur: 55, eur_to_idr: 18000 });
  const [result, setResult] = useState(null);
  const [err, setErr] = useState(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    if (!company) return;
    api.listProducts(company.id).then((p) => {
      setProducts(p);
      if (p.length) setProductId(p[0].id);
    });
  }, [company]);

  const set = (k) => (e) => setForm((f) => ({ ...f, [k]: e.target.value }));

  async function run() {
    if (!productId) return setErr("Select a product first.");
    setBusy(true);
    setErr(null);
    try {
      const r = await api.assessCbam(productId, {
        export_volume_tonnes: Number(form.export_volume_tonnes),
        eu_carbon_price_eur: Number(form.eu_carbon_price_eur),
        eur_to_idr: Number(form.eur_to_idr),
      });
      setResult(r);
    } catch (e) {
      setErr(e.message);
    } finally {
      setBusy(false);
    }
  }

  const savings =
    result && !result.cbam_exempt
      ? result.cbam_liability_idr * 0.2 // illustrative: a 20% intensity cut
      : 0;

  return (
    <div>
      <PageHeader
        title="CBAM Calculator"
        subtitle="EU Carbon Border Adjustment Mechanism exposure — full payments begin 2026."
      />
      {err && <p className="mb-4 text-sm text-destructive">{err}</p>}

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <Card className="lg:col-span-1">
          <CardHeader><CardTitle>Inputs</CardTitle></CardHeader>
          <CardContent className="space-y-3">
            <div>
              <Label>Product</Label>
              <select className="mt-1 h-9 w-full rounded-md border border-input bg-transparent px-3 text-sm" value={productId} onChange={(e) => setProductId(e.target.value)}>
                {products.map((p) => <option key={p.id} value={p.id}>{p.name}</option>)}
              </select>
            </div>
            <div>
              <Label>Export volume to EU (tonnes/year)</Label>
              <Input type="number" value={form.export_volume_tonnes} onChange={set("export_volume_tonnes")} />
            </div>
            <div>
              <Label>EU carbon price (€/tonne)</Label>
              <Input type="number" value={form.eu_carbon_price_eur} onChange={set("eu_carbon_price_eur")} />
            </div>
            <div>
              <Label>EUR → IDR rate</Label>
              <Input type="number" value={form.eur_to_idr} onChange={set("eur_to_idr")} />
            </div>
            <Button onClick={run} disabled={busy} className="w-full">
              <Calculator className="h-4 w-4" /> {busy ? "Calculating…" : "Calculate exposure"}
            </Button>
          </CardContent>
        </Card>

        <div className="lg:col-span-2">
          {!result ? (
            <Card><CardContent className="py-16 text-center text-sm text-muted-foreground">
              <Landmark className="mx-auto mb-3 h-8 w-8 opacity-40" />
              Select a product and calculate to see CBAM exposure.
            </CardContent></Card>
          ) : (
            <div className="space-y-6">
              <div className="grid grid-cols-2 gap-3 sm:grid-cols-3">
                <KpiCard label="Embedded carbon" value={co2e(result.embedded_carbon_kgco2e_per_t)} sub="per tonne" />
                <KpiCard label="EU benchmark" value={co2e(result.eu_benchmark_kgco2e_per_t)} sub={result.product_category} />
                <KpiCard label="vs benchmark" value={pct(result.intensity_vs_benchmark_pct)} tone={result.intensity_vs_benchmark_pct > 0 ? "red" : "teal"} />
                <KpiCard label="Excess above benchmark" value={num(result.excess_above_benchmark_tco2e) + " tCO₂e"} />
                <KpiCard label="CBAM liability" value={idr(result.cbam_liability_idr)} sub={eur(result.cbam_liability_eur, { compact: true })} tone="red" />
                <div className="flex items-center justify-center">
                  {result.cbam_exempt ? (
                    <Badge className="bg-tracera-100 text-tracera-700 border-transparent">CBAM Exempt</Badge>
                  ) : (
                    <Badge variant="destructive">Liable</Badge>
                  )}
                </div>
              </div>

              {!result.cbam_exempt && (
                <Card className="border-destructive/30 bg-destructive/5">
                  <CardContent className="p-5 text-sm">
                    Your exports cost <span className="font-semibold">{idr(result.cbam_liability_idr)}</span> per
                    year in CBAM tariffs at €{form.eu_carbon_price_eur}/t. Cutting embedded carbon to the EU
                    benchmark ({co2e(result.eu_benchmark_kgco2e_per_t)}/t) would make these exports
                    <span className="font-semibold"> CBAM-exempt</span>.
                  </CardContent>
                </Card>
              )}

              <Card>
                <CardHeader><CardTitle>5-Year Cost Projection (3 carbon-price scenarios)</CardTitle></CardHeader>
                <CardContent><CBAMProjection projection={result.projection} /></CardContent>
              </Card>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
