import { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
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
import { ArrowLeft, GitCompare } from "lucide-react";
import PageHeader from "@/components/PageHeader";
import KpiCard from "@/components/KpiCard";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Badge } from "@/components/ui/badge";
import { api } from "@/utils/api";
import { co2e, pct, stageLabel } from "@/utils/format";

export default function Scenarios() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [stageNames, setStageNames] = useState([]);
  const [reductions, setReductions] = useState({});
  const [target, setTarget] = useState("");
  const [result, setResult] = useState(null);
  const [err, setErr] = useState(null);

  useEffect(() => {
    api.scenarioStages(id).then((d) => setStageNames(d.stages || [])).catch((e) => setErr(e.message));
  }, [id]);

  async function run() {
    setErr(null);
    try {
      const payload = {
        reductions: Object.fromEntries(
          Object.entries(reductions).map(([k, v]) => [k, Number(v) || 0])
        ),
        target_co2e: target ? Number(target) : null,
      };
      setResult(await api.runScenario(id, payload));
    } catch (e) {
      setErr(e.message);
    }
  }

  const chartData = result
    ? [
        { name: "Baseline", value: Number(result.base_co2e_kgco2e.toFixed(2)), fill: "#94a3b8" },
        { name: "Scenario", value: Number(result.scenario_co2e_kgco2e.toFixed(2)), fill: "#0891b2" },
      ]
    : [];

  return (
    <div>
      <PageHeader title="Scenario Planner" subtitle="Model per-stage reductions against a target.">
        <Button variant="outline" onClick={() => navigate("/products")}>
          <ArrowLeft className="h-4 w-4" /> Products
        </Button>
      </PageHeader>
      {err && <p className="mb-4 text-sm text-destructive">{err}</p>}

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <Card>
          <CardHeader><CardTitle>Reductions per stage (%)</CardTitle></CardHeader>
          <CardContent className="space-y-3">
            {stageNames.length === 0 && (
              <p className="text-sm text-muted-foreground">No stages — add some on the LCA Builder.</p>
            )}
            {stageNames.map((s) => (
              <div key={s}>
                <Label>{stageLabel(s)}</Label>
                <Input
                  type="number"
                  min="0"
                  max="100"
                  placeholder="0"
                  value={reductions[s] ?? ""}
                  onChange={(e) => setReductions((r) => ({ ...r, [s]: e.target.value }))}
                />
              </div>
            ))}
            <div>
              <Label>Target kgCO₂e / functional unit</Label>
              <Input type="number" step="any" value={target} onChange={(e) => setTarget(e.target.value)} />
            </div>
            <Button onClick={run} disabled={stageNames.length === 0} className="w-full">
              <GitCompare className="h-4 w-4" /> Run scenario
            </Button>
          </CardContent>
        </Card>

        <div className="lg:col-span-2">
          {!result ? (
            <Card><CardContent className="py-16 text-center text-sm text-muted-foreground">
              Set reductions and run to compare against baseline.
            </CardContent></Card>
          ) : (
            <div className="space-y-6">
              <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
                <KpiCard label="Baseline" value={co2e(result.base_co2e_kgco2e)} />
                <KpiCard label="Scenario" value={co2e(result.scenario_co2e_kgco2e)} tone="teal" />
                <KpiCard label="Reduction" value={pct(result.reduction_pct)} sub={co2e(result.reduction_kgco2e)} tone="teal" />
                <div className="flex items-center justify-center">
                  {result.target_met == null ? (
                    <Badge variant="secondary">No target</Badge>
                  ) : result.target_met ? (
                    <Badge className="bg-tracera-100 text-tracera-700 border-transparent">Target met</Badge>
                  ) : (
                    <Badge variant="destructive">Target not met</Badge>
                  )}
                </div>
              </div>
              <Card>
                <CardHeader><CardTitle>Baseline vs Scenario</CardTitle></CardHeader>
                <CardContent>
                  <ResponsiveContainer width="100%" height={260}>
                    <BarChart data={chartData}>
                      <CartesianGrid strokeDasharray="3 3" vertical={false} />
                      <XAxis dataKey="name" fontSize={12} />
                      <YAxis fontSize={11} />
                      <Tooltip formatter={(v) => co2e(v)} />
                      <Bar dataKey="value" radius={[4, 4, 0, 0]}>
                        {chartData.map((d, i) => <Cell key={i} fill={d.fill} />)}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </CardContent>
              </Card>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
