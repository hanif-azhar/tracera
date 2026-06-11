import { useEffect, useState } from "react";
import { FileText, FileSpreadsheet, FileBadge, Braces } from "lucide-react";
import PageHeader from "@/components/PageHeader";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Label } from "@/components/ui/label";
import { useApp } from "@/AppContext";
import { api } from "@/utils/api";

export default function Reports() {
  const { company } = useApp();
  const [products, setProducts] = useState([]);
  const [productId, setProductId] = useState("");
  const [err, setErr] = useState(null);
  const [msg, setMsg] = useState(null);

  useEffect(() => {
    if (!company) return;
    api.listProducts(company.id).then((p) => {
      setProducts(p);
      if (p.length) setProductId(p[0].id);
    });
  }, [company]);

  const name = products.find((p) => p.id === productId)?.name?.replaceAll(" ", "_") || "product";

  async function guard(fn) {
    setErr(null);
    setMsg(null);
    try {
      await fn();
      setMsg("Export started.");
    } catch (e) {
      setErr(e.message);
    }
  }

  function downloadJson() {
    guard(async () => {
      const data = await api.exportJson(productId);
      const blob = new Blob([JSON.stringify(data, null, 2)], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `LCA_${name}.json`;
      a.click();
      URL.revokeObjectURL(url);
    });
  }

  const actions = [
    { label: "Full LCA Report (PDF)", icon: FileText, fn: () => guard(() => api.exportPdf(productId, `LCA_${name}.pdf`)) },
    { label: "LCA Workbook (Excel)", icon: FileSpreadsheet, fn: () => guard(() => api.exportExcel(productId, `LCA_${name}.xlsx`)) },
    { label: "EPD Document (PDF)", icon: FileBadge, fn: () => guard(() => api.exportEpdPdf(productId, `EPD_${name}.pdf`)) },
    { label: "JSON Snapshot", icon: Braces, fn: downloadJson },
  ];

  return (
    <div>
      <PageHeader title="Reports" subtitle="Export full LCA reports, EPD documents, and machine-readable data." />
      {err && <p className="mb-4 text-sm text-destructive">{err}</p>}
      {msg && <p className="mb-4 text-sm text-tracera-600">{msg}</p>}

      <Card className="max-w-xl">
        <CardHeader><CardTitle>Export</CardTitle></CardHeader>
        <CardContent className="space-y-4">
          <div>
            <Label>Product</Label>
            <select className="mt-1 h-9 w-full rounded-md border border-input bg-transparent px-3 text-sm" value={productId} onChange={(e) => setProductId(e.target.value)}>
              {products.map((p) => <option key={p.id} value={p.id}>{p.name}</option>)}
            </select>
          </div>
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
            {actions.map(({ label, icon: Icon, fn }) => (
              <Button key={label} variant="outline" className="justify-start" onClick={fn} disabled={!productId}>
                <Icon className="h-4 w-4" /> {label}
              </Button>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
