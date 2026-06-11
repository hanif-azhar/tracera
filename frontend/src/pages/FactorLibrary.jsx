import { useEffect, useState } from "react";
import { Plus, Search, Trash2, Download } from "lucide-react";
import PageHeader from "@/components/PageHeader";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { api } from "@/utils/api";
import { num } from "@/utils/format";

const CATEGORIES = ["", "material", "energy", "transport", "waste"];
const BLANK = { name: "", category: "material", factor_value: "", unit: "kgCO2e/kg", region: "Indonesia", year: new Date().getFullYear(), source: "" };

export default function FactorLibrary() {
  const [factors, setFactors] = useState([]);
  const [filter, setFilter] = useState({ category: "", region: "", q: "" });
  const [form, setForm] = useState(BLANK);
  const [open, setOpen] = useState(false);
  const [err, setErr] = useState(null);

  function load() {
    const params = Object.fromEntries(Object.entries(filter).filter(([, v]) => v));
    const fetcher = Object.keys(params).length ? api.searchFactors(params) : api.listFactors();
    fetcher.then(setFactors).catch((e) => setErr(e.message));
  }
  useEffect(load, [filter]);

  const set = (k) => (e) => setForm((f) => ({ ...f, [k]: e.target.value }));

  async function create(e) {
    e.preventDefault();
    if (!form.name.trim() || !form.factor_value) return setErr("Name and factor value required.");
    setErr(null);
    try {
      await api.createFactor({
        ...form,
        factor_value: Number(form.factor_value),
        year: Number(form.year),
      });
      setForm(BLANK);
      setOpen(false);
      load();
    } catch (e) {
      setErr(e.message);
    }
  }

  async function remove(id) {
    if (!confirm("Delete this factor?")) return;
    await api.deleteFactor(id);
    load();
  }

  function downloadCsv() {
    const header = ["name", "category", "factor_value", "unit", "region", "year", "source"];
    const rows = factors.map((f) => header.map((h) => `"${f[h] ?? ""}"`).join(","));
    const csv = [header.join(","), ...rows].join("\n");
    const url = URL.createObjectURL(new Blob([csv], { type: "text/csv" }));
    const a = document.createElement("a");
    a.href = url;
    a.download = "lca_factors.csv";
    a.click();
    URL.revokeObjectURL(url);
  }

  return (
    <div>
      <PageHeader title="Factor Library" subtitle="LCA emission factors — Ecoinvent, DEFRA, PLN, and custom.">
        <Button variant="outline" onClick={downloadCsv}><Download className="h-4 w-4" /> CSV</Button>
        <Button onClick={() => setOpen((v) => !v)}><Plus className="h-4 w-4" /> Add factor</Button>
      </PageHeader>
      {err && <p className="mb-4 text-sm text-destructive">{err}</p>}

      <Card className="mb-4">
        <CardContent className="flex flex-wrap items-end gap-3 p-4">
          <div className="relative flex-1 min-w-[200px]">
            <Search className="absolute left-2.5 top-2.5 h-4 w-4 text-muted-foreground" />
            <Input className="pl-8" placeholder="Search by name" value={filter.q} onChange={(e) => setFilter((f) => ({ ...f, q: e.target.value }))} />
          </div>
          <select className="h-9 rounded-md border border-input bg-transparent px-3 text-sm" value={filter.category} onChange={(e) => setFilter((f) => ({ ...f, category: e.target.value }))}>
            {CATEGORIES.map((c) => <option key={c} value={c}>{c || "All categories"}</option>)}
          </select>
          <Input className="w-40" placeholder="Region" value={filter.region} onChange={(e) => setFilter((f) => ({ ...f, region: e.target.value }))} />
        </CardContent>
      </Card>

      {open && (
        <Card className="mb-4">
          <CardContent className="p-4">
            <form onSubmit={create} className="grid grid-cols-2 gap-3 sm:grid-cols-4">
              <Input placeholder="Name" value={form.name} onChange={set("name")} />
              <select className="h-9 rounded-md border border-input bg-transparent px-3 text-sm" value={form.category} onChange={set("category")}>
                {CATEGORIES.filter(Boolean).map((c) => <option key={c} value={c}>{c}</option>)}
              </select>
              <Input type="number" step="any" placeholder="Factor value" value={form.factor_value} onChange={set("factor_value")} />
              <Input placeholder="Unit" value={form.unit} onChange={set("unit")} />
              <Input placeholder="Region" value={form.region} onChange={set("region")} />
              <Input type="number" placeholder="Year" value={form.year} onChange={set("year")} />
              <Input placeholder="Source" value={form.source} onChange={set("source")} />
              <Button type="submit">Save factor</Button>
            </form>
          </CardContent>
        </Card>
      )}

      <Card>
        <CardContent className="p-0">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b text-left text-muted-foreground">
                <th className="px-4 py-2">Name</th>
                <th className="px-4 py-2">Category</th>
                <th className="px-4 py-2 text-right">Factor</th>
                <th className="px-4 py-2">Unit</th>
                <th className="px-4 py-2">Region</th>
                <th className="px-4 py-2">Source</th>
                <th className="px-4 py-2"></th>
              </tr>
            </thead>
            <tbody>
              {factors.map((f) => (
                <tr key={f.id} className="border-b last:border-0">
                  <td className="px-4 py-2 font-medium">{f.name}</td>
                  <td className="px-4 py-2 text-muted-foreground">{f.category}</td>
                  <td className="px-4 py-2 text-right">{num(f.factor_value, 4)}</td>
                  <td className="px-4 py-2 text-muted-foreground">{f.unit}</td>
                  <td className="px-4 py-2 text-muted-foreground">{f.region}</td>
                  <td className="px-4 py-2 text-xs text-muted-foreground">{f.source}</td>
                  <td className="px-4 py-2 text-right">
                    <button onClick={() => remove(f.id)} className="text-muted-foreground hover:text-destructive">
                      <Trash2 className="h-3.5 w-3.5" />
                    </button>
                  </td>
                </tr>
              ))}
              {factors.length === 0 && (
                <tr><td colSpan={7} className="px-4 py-6 text-center text-muted-foreground">No factors found.</td></tr>
              )}
            </tbody>
          </table>
        </CardContent>
      </Card>
    </div>
  );
}
