import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { Plus, Layers, FileBadge, GitCompare, Trash2 } from "lucide-react";
import PageHeader from "@/components/PageHeader";
import { Card, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { useApp } from "@/AppContext";
import { api } from "@/utils/api";

const CATEGORIES = ["cement", "steel", "palm_oil", "textile", "aluminium", "fertilizer", "other"];
const BOUNDARIES = [
  ["cradle_to_gate", "Cradle to gate (A1–A3)"],
  ["cradle_to_grave", "Cradle to grave (A1–C)"],
  ["gate_to_gate", "Gate to gate (A3)"],
];

const BLANK = {
  name: "",
  category: "cement",
  functional_unit: "1 tonne",
  functional_unit_amount: 1.0,
  system_boundary: "cradle_to_gate",
  reference_year: new Date().getFullYear(),
  description: "",
};

export default function Products() {
  const { company } = useApp();
  const navigate = useNavigate();
  const [products, setProducts] = useState([]);
  const [form, setForm] = useState(BLANK);
  const [open, setOpen] = useState(false);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState(null);

  function load() {
    if (!company) return;
    api.listProducts(company.id).then(setProducts).catch((e) => setErr(e.message));
  }
  useEffect(load, [company]);

  async function create(e) {
    e.preventDefault();
    if (!form.name.trim()) return setErr("Product name is required.");
    setBusy(true);
    setErr(null);
    try {
      await api.createProduct(company.id, {
        ...form,
        functional_unit_amount: Number(form.functional_unit_amount),
        reference_year: Number(form.reference_year),
      });
      setForm(BLANK);
      setOpen(false);
      load();
    } catch (e) {
      setErr(e.message);
    } finally {
      setBusy(false);
    }
  }

  async function remove(id) {
    if (!confirm("Delete this product and all its LCA data?")) return;
    await api.deleteProduct(id);
    load();
  }

  const set = (k) => (e) => setForm((f) => ({ ...f, [k]: e.target.value }));

  return (
    <div>
      <PageHeader title="Products" subtitle="Your product portfolio — one product is one LCA study.">
        <Button onClick={() => setOpen((v) => !v)}>
          <Plus className="h-4 w-4" /> New Product
        </Button>
      </PageHeader>

      {err && <p className="mb-4 text-sm text-destructive">{err}</p>}

      {open && (
        <Card className="mb-6">
          <CardContent className="p-6">
            <form onSubmit={create} className="grid grid-cols-1 gap-4 sm:grid-cols-2">
              <div className="sm:col-span-2">
                <Label>Product name</Label>
                <Input value={form.name} onChange={set("name")} placeholder="Semen Merah Putih OPC 43" />
              </div>
              <div>
                <Label>Category</Label>
                <select className="mt-1 h-9 w-full rounded-md border border-input bg-transparent px-3 text-sm" value={form.category} onChange={set("category")}>
                  {CATEGORIES.map((c) => <option key={c} value={c}>{c}</option>)}
                </select>
              </div>
              <div>
                <Label>System boundary</Label>
                <select className="mt-1 h-9 w-full rounded-md border border-input bg-transparent px-3 text-sm" value={form.system_boundary} onChange={set("system_boundary")}>
                  {BOUNDARIES.map(([v, l]) => <option key={v} value={v}>{l}</option>)}
                </select>
              </div>
              <div>
                <Label>Functional unit</Label>
                <Input value={form.functional_unit} onChange={set("functional_unit")} placeholder="1 tonne of cement" />
              </div>
              <div>
                <Label>Functional unit amount</Label>
                <Input type="number" step="any" value={form.functional_unit_amount} onChange={set("functional_unit_amount")} />
              </div>
              <div>
                <Label>Reference year</Label>
                <Input type="number" value={form.reference_year} onChange={set("reference_year")} />
              </div>
              <div className="sm:col-span-2 flex justify-end gap-2">
                <Button type="button" variant="outline" onClick={() => setOpen(false)}>Cancel</Button>
                <Button type="submit" disabled={busy}>{busy ? "Creating…" : "Create product"}</Button>
              </div>
            </form>
          </CardContent>
        </Card>
      )}

      <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
        {products.map((p) => (
          <Card key={p.id}>
            <CardContent className="p-5">
              <div className="flex items-start justify-between">
                <div>
                  <div className="font-semibold">{p.name}</div>
                  <div className="text-xs text-muted-foreground">
                    {p.category} · {p.functional_unit}
                  </div>
                </div>
                <button onClick={() => remove(p.id)} className="text-muted-foreground hover:text-destructive">
                  <Trash2 className="h-4 w-4" />
                </button>
              </div>
              <div className="mt-2 text-[11px] uppercase tracking-wide text-muted-foreground">
                {p.system_boundary.replaceAll("_", " ")}
              </div>
              <div className="mt-4 flex flex-wrap gap-2">
                <Button size="sm" variant="outline" onClick={() => navigate(`/products/${p.id}/lca`)}>
                  <Layers className="h-3.5 w-3.5" /> LCA
                </Button>
                <Button size="sm" variant="outline" onClick={() => navigate(`/products/${p.id}/epd`)}>
                  <FileBadge className="h-3.5 w-3.5" /> EPD
                </Button>
                <Button size="sm" variant="outline" onClick={() => navigate(`/products/${p.id}/scenarios`)}>
                  <GitCompare className="h-3.5 w-3.5" /> Scenarios
                </Button>
              </div>
            </CardContent>
          </Card>
        ))}
        {products.length === 0 && (
          <p className="text-sm text-muted-foreground">No products yet. Create one to start an LCA study.</p>
        )}
      </div>
    </div>
  );
}
