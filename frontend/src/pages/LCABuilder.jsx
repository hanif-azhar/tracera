import { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { Plus, Trash2, Calculator, ArrowLeft, Activity } from "lucide-react";
import PageHeader from "@/components/PageHeader";
import KpiCard from "@/components/KpiCard";
import GradeBadge from "@/components/GradeBadge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import SankeyChart from "@/components/charts/SankeyChart";
import HotspotChart from "@/components/charts/HotspotChart";
import BenchmarkChart from "@/components/charts/BenchmarkChart";
import { api } from "@/utils/api";
import { co2e, num, pct, stageLabel } from "@/utils/format";

const STAGES = [
  "A1_raw_materials",
  "A2_transport",
  "A3_manufacturing",
  "A4_transport_to_site",
  "B_use",
  "C_end_of_life",
];
const BLANK = { stage_name: "A1_raw_materials", material_name: "", amount: "", unit: "kg", emission_factor: "", allocation_factor: 1.0, ef_source: "", data_type: "measured" };

export default function LCABuilder() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [product, setProduct] = useState(null);
  const [stages, setStages] = useState([]);
  const [form, setForm] = useState(BLANK);
  const [result, setResult] = useState(null);
  const [sensitivity, setSensitivity] = useState(null);
  const [err, setErr] = useState(null);
  const [busy, setBusy] = useState(false);

  function loadStages() {
    api.listStages(id).then(setStages).catch((e) => setErr(e.message));
  }
  useEffect(() => {
    api.getProduct(id).then(setProduct).catch((e) => setErr(e.message));
    loadStages();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [id]);

  const set = (k) => (e) => setForm((f) => ({ ...f, [k]: e.target.value }));

  async function addStage(e) {
    e.preventDefault();
    if (!form.amount || !form.emission_factor) return setErr("Amount and emission factor are required.");
    setErr(null);
    try {
      await api.addStage(id, {
        ...form,
        amount: Number(form.amount),
        emission_factor: Number(form.emission_factor),
        allocation_factor: Number(form.allocation_factor),
      });
      setForm({ ...BLANK, stage_name: form.stage_name });
      loadStages();
    } catch (e) {
      setErr(e.message);
    }
  }

  async function removeStage(stageId) {
    await api.deleteStage(stageId);
    loadStages();
    setResult(null);
  }

  async function calculate() {
    setBusy(true);
    setErr(null);
    try {
      const [r, s] = await Promise.all([api.calculate(id), api.sensitivity(id, 0.1)]);
      setResult(r);
      setSensitivity(s);
    } catch (e) {
      setErr(e.message);
    } finally {
      setBusy(false);
    }
  }

  // Live running total as stages are added (before a saved calculation).
  const liveTotal = stages.reduce((sum, s) => sum + (s.co2e_kgco2e || 0), 0);

  return (
    <div>
      <PageHeader
        title={product ? product.name : "LCA Builder"}
        subtitle={
          product &&
          `${product.functional_unit} · ${product.system_boundary.replaceAll("_", " ")}`
        }
      >
        <Button variant="outline" onClick={() => navigate("/products")}>
          <ArrowLeft className="h-4 w-4" /> Products
        </Button>
        <Button onClick={calculate} disabled={busy || stages.length === 0}>
          <Calculator className="h-4 w-4" /> {busy ? "Calculating…" : "Calculate"}
        </Button>
      </PageHeader>

      {err && <p className="mb-4 text-sm text-destructive">{err}</p>}

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        {/* Stage builder */}
        <Card>
          <CardHeader>
            <CardTitle>Lifecycle Stages</CardTitle>
          </CardHeader>
          <CardContent>
            <form onSubmit={addStage} className="grid grid-cols-2 gap-2">
              <select className="col-span-2 h-9 rounded-md border border-input bg-transparent px-2 text-sm" value={form.stage_name} onChange={set("stage_name")}>
                {STAGES.map((s) => <option key={s} value={s}>{stageLabel(s)}</option>)}
              </select>
              <Input placeholder="Material" value={form.material_name} onChange={set("material_name")} />
              <Input placeholder="EF source" value={form.ef_source} onChange={set("ef_source")} />
              <Input type="number" step="any" placeholder="Amount" value={form.amount} onChange={set("amount")} />
              <Input placeholder="Unit (kg, kWh…)" value={form.unit} onChange={set("unit")} />
              <Input type="number" step="any" placeholder="Emission factor" value={form.emission_factor} onChange={set("emission_factor")} />
              <Input type="number" step="any" placeholder="Allocation (0–1)" value={form.allocation_factor} onChange={set("allocation_factor")} />
              <Button type="submit" className="col-span-2" variant="outline">
                <Plus className="h-4 w-4" /> Add stage
              </Button>
            </form>

            <div className="mt-4 overflow-x-auto">
              <table className="w-full text-xs">
                <thead>
                  <tr className="border-b text-left text-muted-foreground">
                    <th className="py-1.5">Stage</th>
                    <th className="py-1.5">Material</th>
                    <th className="py-1.5 text-right">Amount</th>
                    <th className="py-1.5 text-right">EF</th>
                    <th className="py-1.5 text-right">kgCO₂e</th>
                    <th></th>
                  </tr>
                </thead>
                <tbody>
                  {stages.map((s) => (
                    <tr key={s.id} className="border-b">
                      <td className="py-1.5">{stageLabel(s.stage_name)}</td>
                      <td className="py-1.5">{s.material_name || "—"}</td>
                      <td className="py-1.5 text-right">{num(s.amount)} {s.unit}</td>
                      <td className="py-1.5 text-right">{num(s.emission_factor, 4)}</td>
                      <td className="py-1.5 text-right font-medium">{num(s.co2e_kgco2e)}</td>
                      <td className="py-1.5 text-right">
                        <button onClick={() => removeStage(s.id)} className="text-muted-foreground hover:text-destructive">
                          <Trash2 className="h-3.5 w-3.5" />
                        </button>
                      </td>
                    </tr>
                  ))}
                  {stages.length === 0 && (
                    <tr><td colSpan={6} className="py-4 text-center text-muted-foreground">No stages yet.</td></tr>
                  )}
                </tbody>
              </table>
            </div>
            <div className="mt-3 text-right text-sm">
              Live total: <span className="font-semibold">{co2e(liveTotal)}</span>
            </div>
          </CardContent>
        </Card>

        {/* Results panel */}
        <Card>
          <CardHeader className="flex-row items-center justify-between">
            <CardTitle>Results</CardTitle>
            {result && <GradeBadge grade={result.data_quality_grade} score={result.data_quality_score} />}
          </CardHeader>
          <CardContent>
            {!result ? (
              <p className="py-8 text-center text-sm text-muted-foreground">
                Calculate to see footprint, hotspot and data quality.
              </p>
            ) : (
              <div className="space-y-4">
                <div className="grid grid-cols-2 gap-3">
                  <KpiCard label="CO₂e / functional unit" value={co2e(result.co2e_per_functional_unit)} tone="teal" />
                  <KpiCard label="Hotspot" value={stageLabel(result.hotspot_stage)} sub={pct(result.hotspot_pct) + " of total"} icon={Activity} />
                </div>
                {result.data_quality_issues?.length > 0 && (
                  <ul className="rounded-md bg-amber-50 p-3 text-xs text-amber-800">
                    {result.data_quality_issues.map((i, n) => <li key={n}>• {i}</li>)}
                  </ul>
                )}
              </div>
            )}
          </CardContent>
        </Card>
      </div>

      {result && (
        <div className="mt-6 grid grid-cols-1 gap-6 lg:grid-cols-2">
          <Card>
            <CardHeader><CardTitle>Material Flow (Sankey)</CardTitle></CardHeader>
            <CardContent><SankeyChart data={result.sankey} /></CardContent>
          </Card>
          <Card>
            <CardHeader><CardTitle>Hotspot Breakdown</CardTitle></CardHeader>
            <CardContent><HotspotChart breakdown={result.stage_breakdown} /></CardContent>
          </Card>
          <Card>
            <CardHeader><CardTitle>vs Industry Benchmark</CardTitle></CardHeader>
            <CardContent>
              <BenchmarkChart
                productCo2e={result.co2e_per_functional_unit}
                benchmarkCo2e={result.benchmark_co2e}
                source={result.benchmark_source}
              />
            </CardContent>
          </Card>
          <Card>
            <CardHeader><CardTitle>Sensitivity (±10% EF)</CardTitle></CardHeader>
            <CardContent>
              {sensitivity ? (
                <table className="w-full text-xs">
                  <thead>
                    <tr className="border-b text-left text-muted-foreground">
                      <th className="py-1.5">Stage / material</th>
                      <th className="py-1.5 text-right">Sensitivity</th>
                    </tr>
                  </thead>
                  <tbody>
                    {sensitivity.sensitivities.map((s, i) => (
                      <tr key={i} className="border-b">
                        <td className="py-1.5">{s.material || stageLabel(s.stage)}</td>
                        <td className="py-1.5 text-right font-medium">{pct(s.sensitivity_pct)}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              ) : (
                <p className="text-sm text-muted-foreground">—</p>
              )}
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  );
}
