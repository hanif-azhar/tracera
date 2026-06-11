import { createContext, useContext, useEffect, useState } from "react";
import { api } from "@/utils/api";

const AppContext = createContext(null);
const LS_COMPANY = "tracera.companyId";

// Single-user, single-company MVP (no auth — GUIDELINES §11 note 10). The
// backend seeds a demo company with sample products on first run, so there is
// always a company to land on. The active company is remembered in localStorage.
export function AppProvider({ children }) {
  const [companies, setCompanies] = useState([]);
  const [company, setCompanyState] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  async function bootstrap() {
    setLoading(true);
    try {
      const list = await api.listCompanies();
      setCompanies(list);
      if (!list.length) {
        setCompanyState(null);
        setError(null);
        return;
      }
      const storedId = localStorage.getItem(LS_COMPANY);
      const active = list.find((c) => c.id === storedId) ?? list[0];
      setCompanyState(active);
      localStorage.setItem(LS_COMPANY, active.id);
      setError(null);
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    bootstrap();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  function selectCompany(id) {
    const next = companies.find((c) => c.id === id);
    if (!next) return;
    setCompanyState(next);
    localStorage.setItem(LS_COMPANY, id);
  }

  async function createCompany(data) {
    const created = await api.createCompany(data);
    const list = await api.listCompanies();
    setCompanies(list);
    setCompanyState(created);
    localStorage.setItem(LS_COMPANY, created.id);
    return created;
  }

  return (
    <AppContext.Provider
      value={{
        companies,
        company,
        loading,
        error,
        selectCompany,
        createCompany,
        refresh: bootstrap,
      }}
    >
      {children}
    </AppContext.Provider>
  );
}

export function useApp() {
  const ctx = useContext(AppContext);
  if (!ctx) throw new Error("useApp must be used within AppProvider");
  return ctx;
}
