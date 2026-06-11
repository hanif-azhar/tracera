import { Badge } from "@/components/ui/badge";

// Data quality grade pill (A/B/C/D). Always shown prominently on LCA results
// — low quality data means low confidence in CBAM declarations (GUIDELINES §11
// note 8).
const STYLES = {
  A: "bg-tracera-100 text-tracera-700 border-transparent",
  B: "bg-emerald-100 text-emerald-700 border-transparent",
  C: "bg-amber-100 text-amber-700 border-transparent",
  D: "bg-red-100 text-red-700 border-transparent",
};

export default function GradeBadge({ grade, score }) {
  if (!grade) return null;
  return (
    <Badge className={STYLES[grade] || ""}>
      Data quality {grade}
      {score != null && <span className="ml-1 opacity-70">· {Math.round(score)}</span>}
    </Badge>
  );
}
