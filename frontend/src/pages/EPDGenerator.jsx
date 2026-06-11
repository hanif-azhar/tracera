import { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { ArrowLeft, Download, FileBadge } from "lucide-react";
import PageHeader from "@/components/PageHeader";
import GradeBadge from "@/components/GradeBadge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { api } from "@/utils/api";
import { co2e, num, pct } from "@/utils/format";

export default function EPDGenerator() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [epd, setEpd] = useState(null);
  const [err, setErr] = useState(null);

  useEffect(() => {
    api.generateEpd(id).then(setEpd).catch((e) => setErr(e.message));
  }, [id]);

  async function downloadPdf() {
    try {
      await api.exportEpdPdf(id, `EPD_${epd.product.name.replaceAll(" ", "_")}.pdf`);
    } catch (e) {
      setErr(e.message);
    }
  }

  function downloadJson() {
    const blob = new Blob([JSON.stringify(epd, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `EPD_${epd.product.name.replaceAll(" ", "_")}.json`;
    a.click();
    URL.revokeObjectURL(url);
  }

  return (
    <div>
      <PageHeader
        title="EPD Generator"
        subtitle="ISO 14025 / ISO 14067 · EN 15804 environmental product declaration"
      >
        <Button variant="outline" onClick={() => navigate("/products")}>
          <ArrowLeft className="h-4 w-4" /> Products
        </Button>
        {epd && (
          <>
            <Button variant="outline" onClick={downloadJson}>
              <Download className="h-4 w-4" /> JSON
            </Button>
            <Button onClick={downloadPdf}>
              <Download className="h-4 w-4" /> PDF
            </Button>
          </>
        )}
      </PageHeader>

      {err && <p className="mb-4 text-sm text-destructive">{err}</p>}
      {!epd ? (
        <p className="text-muted-foreground">Generating EPD…</p>
      ) : (
        <div className="space-y-6">
          <Card>
            <CardHeader className="flex-row items-center justify-between">
              <CardTitle className="flex items-center gap-2">
                <FileBadge className="h-5 w-5 text-tracera-600" /> {epd.product.name}
              </CardTitle>
              <div className="flex items-center gap-2">
                <GradeBadge grade={epd.data_quality_grade} score={epd.data_quality_score} />
                <Badge variant={epd.verified ? "default" : "secondary"}>
                  {epd.verified ? "Verified" : "Self-declared"}
                </Badge>
              </div>
            </CardHeader>
            <CardContent>
              <dl className="grid grid-cols-2 gap-x-8 gap-y-2 text-sm sm:grid-cols-3">
                <Field label="Manufacturer" value={epd.product.manufacturer || "—"} />
                <Field label="Category" value={epd.product.category || "—"} />
                <Field label="Functional unit" value={epd.product.functional_unit || "—"} />
                <Field label="System boundary" value={(epd.product.system_boundary || "").replaceAll("_", " ")} />
                <Field label="Reference year" value={epd.product.reference_year || "—"} />
                <Field label="Total GWP" value={co2e(epd.total_gwp_kgco2e)} />
              </dl>
            </CardContent>
          </Card>

          <Card>
            <CardHeader><CardTitle>GWP by Module (EN 15804)</CardTitle></CardHeader>
            <CardContent>
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b text-left text-muted-foreground">
                    <th className="py-2">Module</th>
                    <th className="py-2">Lifecycle stage</th>
                    <th className="py-2 text-right">GWP (kgCO₂e)</th>
                    <th className="py-2 text-right">% of total</th>
                  </tr>
                </thead>
                <tbody>
                  {epd.modules.map((m) => (
                    <tr key={m.module} className="border-b">
                      <td className="py-2 font-medium">{m.module}</td>
                      <td className="py-2">{m.label}</td>
                      <td className="py-2 text-right">{num(m.gwp_kgco2e, 3)}</td>
                      <td className="py-2 text-right">{pct(m.pct_of_total)}</td>
                    </tr>
                  ))}
                  <tr className="font-semibold">
                    <td className="py-2" colSpan={2}>Total</td>
                    <td className="py-2 text-right">{num(epd.total_gwp_kgco2e, 3)}</td>
                    <td className="py-2 text-right">100%</td>
                  </tr>
                </tbody>
              </table>
            </CardContent>
          </Card>

          <p className="rounded-md bg-amber-50 p-3 text-xs text-amber-800">
            {epd.verification_note} This is a self-declared EPD — third-party verification is
            recommended for formal EU market access.
          </p>
        </div>
      )}
    </div>
  );
}

function Field({ label, value }) {
  return (
    <div>
      <dt className="text-xs uppercase tracking-wide text-muted-foreground">{label}</dt>
      <dd className="font-medium">{value}</dd>
    </div>
  );
}
