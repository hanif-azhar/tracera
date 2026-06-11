import { NavLink } from "react-router-dom";
import {
  LayoutDashboard,
  Package,
  Layers,
  Landmark,
  FileBadge,
  GitCompare,
  BookOpen,
  FileText,
  History as HistoryIcon,
  Footprints,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { useApp } from "@/AppContext";

const NAV = [
  { to: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { to: "/products", label: "Products", icon: Package },
  { to: "/cbam", label: "CBAM Calculator", icon: Landmark },
  { to: "/factors", label: "Factor Library", icon: BookOpen },
  { to: "/reports", label: "Reports", icon: FileText },
  { to: "/history", label: "History", icon: HistoryIcon },
];

export default function Navbar() {
  const { company, companies, selectCompany } = useApp();
  return (
    <aside className="flex h-screen w-60 flex-col border-r bg-card">
      <div className="flex items-center gap-2 px-5 py-5">
        <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-tracera-500 text-white">
          <Footprints className="h-5 w-5" />
        </div>
        <div>
          <div className="text-lg font-bold leading-none text-tracera-700">Tracera</div>
          <div className="text-[10px] uppercase tracking-wider text-muted-foreground">
            Product Footprint
          </div>
        </div>
      </div>

      {companies.length > 1 && (
        <div className="px-3 pb-3">
          <select
            value={company?.id ?? ""}
            onChange={(e) => selectCompany(e.target.value)}
            className="w-full rounded-md border border-input bg-transparent px-2 py-1.5 text-sm"
          >
            {companies.map((c) => (
              <option key={c.id} value={c.id}>
                {c.name}
              </option>
            ))}
          </select>
        </div>
      )}

      <nav className="flex-1 space-y-1 px-3">
        {NAV.map(({ to, label, icon: Icon }) => (
          <NavLink
            key={to}
            to={to}
            className={({ isActive }) =>
              cn(
                "flex items-center gap-3 rounded-md px-3 py-2 text-sm font-medium transition-colors",
                isActive
                  ? "bg-tracera-100 text-tracera-700"
                  : "text-muted-foreground hover:bg-accent hover:text-foreground"
              )
            }
          >
            <Icon className="h-4 w-4" />
            {label}
          </NavLink>
        ))}
        <div className="px-3 pb-1 pt-4 text-[10px] font-semibold uppercase tracking-wider text-muted-foreground">
          Per product
        </div>
        <div className="flex items-center gap-3 rounded-md px-3 py-2 text-xs text-muted-foreground">
          <Layers className="h-4 w-4" /> LCA Builder
        </div>
        <div className="flex items-center gap-3 rounded-md px-3 py-2 text-xs text-muted-foreground">
          <FileBadge className="h-4 w-4" /> EPD Generator
        </div>
        <div className="flex items-center gap-3 rounded-md px-3 py-2 text-xs text-muted-foreground">
          <GitCompare className="h-4 w-4" /> Scenarios
        </div>
      </nav>

      <div className="border-t px-5 py-4 text-xs text-muted-foreground">
        <div className="font-medium text-foreground">{company?.name ?? "—"}</div>
        <div>{company?.industry ?? ""} · Lunavia Suite</div>
      </div>
    </aside>
  );
}
