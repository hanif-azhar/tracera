import { Navigate, Route, Routes } from "react-router-dom";
import Navbar from "@/components/Navbar";
import { useApp } from "@/AppContext";

import Dashboard from "@/pages/Dashboard";
import Products from "@/pages/Products";
import LCABuilder from "@/pages/LCABuilder";
import CBAMCalculator from "@/pages/CBAMCalculator";
import EPDGenerator from "@/pages/EPDGenerator";
import Scenarios from "@/pages/Scenarios";
import FactorLibrary from "@/pages/FactorLibrary";
import Reports from "@/pages/Reports";
import History from "@/pages/History";

export default function App() {
  const { loading, error } = useApp();

  return (
    <div className="flex min-h-screen">
      <Navbar />
      <main className="flex-1 overflow-y-auto">
        <div className="mx-auto max-w-6xl px-8 py-8">
          {error && (
            <div className="mb-4 rounded-md border border-destructive/30 bg-destructive/10 px-4 py-3 text-sm text-destructive">
              Backend error: {error}. Make sure the API is running on port 8006.
            </div>
          )}
          {loading ? (
            <div className="py-24 text-center text-muted-foreground">Loading Tracera…</div>
          ) : (
            <Routes>
              <Route path="/" element={<Navigate to="/dashboard" replace />} />
              <Route path="/dashboard" element={<Dashboard />} />
              <Route path="/products" element={<Products />} />
              <Route path="/products/:id/lca" element={<LCABuilder />} />
              <Route path="/products/:id/epd" element={<EPDGenerator />} />
              <Route path="/products/:id/scenarios" element={<Scenarios />} />
              <Route path="/cbam" element={<CBAMCalculator />} />
              <Route path="/factors" element={<FactorLibrary />} />
              <Route path="/reports" element={<Reports />} />
              <Route path="/history" element={<History />} />
              <Route path="*" element={<Navigate to="/dashboard" replace />} />
            </Routes>
          )}
        </div>
      </main>
    </div>
  );
}
