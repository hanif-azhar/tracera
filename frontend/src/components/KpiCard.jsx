import { Card, CardContent } from "@/components/ui/card";
import { cn } from "@/lib/utils";

// Compact KPI tile used across the dashboard and result panels.
export default function KpiCard({ label, value, sub, icon: Icon, tone = "default" }) {
  const tones = {
    default: "text-foreground",
    teal: "text-tracera-600",
    red: "text-destructive",
    muted: "text-muted-foreground",
  };
  return (
    <Card>
      <CardContent className="p-5">
        <div className="flex items-start justify-between">
          <div className="text-xs font-medium uppercase tracking-wide text-muted-foreground">
            {label}
          </div>
          {Icon && <Icon className="h-4 w-4 text-muted-foreground" />}
        </div>
        <div className={cn("mt-2 text-2xl font-bold", tones[tone])}>{value}</div>
        {sub && <div className="mt-1 text-xs text-muted-foreground">{sub}</div>}
      </CardContent>
    </Card>
  );
}
