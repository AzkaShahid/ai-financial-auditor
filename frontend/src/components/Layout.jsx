import { useState } from "react";

import {
  NavLink,
  Outlet,
  Link,
} from "react-router-dom";

import {
  ShieldCheck,
  LayoutDashboard,
  FileUp,
  Files,
  ClipboardCheck,
  BrainCircuit,
  Menu,
  X,
  Circle,
} from "lucide-react";

import useApiData from "../hooks/useApiData";
import { getHealth } from "../api/auditApi";

const navigation = [
  { to: "/", label: "Overview", icon: LayoutDashboard },
  { to: "/upload", label: "Document Upload", icon: FileUp },
  { to: "/audits", label: "Audit Records", icon: Files },
  { to: "/reviews", label: "Review Center", icon: ClipboardCheck },
  { to: "/insights", label: "AI Insights", icon: BrainCircuit },
];

export default function Layout() {
  const [open, setOpen] = useState(false);

  const { data, loading } = useApiData(getHealth);

  const connected = data?.status === "healthy";

  return (
    <div className="min-h-screen">
      {open && (
        <button
          className="fixed inset-0 z-30 bg-black/40 lg:hidden"
          onClick={() => setOpen(false)}
          aria-label="Close navigation"
        />
      )}

      <aside
        className={`fixed inset-y-0 left-0 z-40
          flex w-64 flex-col bg-slate-950
          text-white transition-transform
          lg:translate-x-0
          ${open ? "translate-x-0" : "-translate-x-full"}`}
      >
        <Link
          to="/"
          className="flex items-center gap-3 px-6 py-7"
        >
          <div className="rounded-xl bg-blue-600 p-2.5">
            <ShieldCheck size={25} />
          </div>

          <div>
            <h1 className="text-lg font-bold">
              LedgerGuard
            </h1>

            <p className="text-[10px] tracking-widest
              text-slate-400">
              AI FINANCIAL AUDITOR
            </p>
          </div>
        </Link>

        <div className="px-5 pt-6">
          <p className="mb-3 px-3 text-[10px]
            font-semibold tracking-widest text-slate-500">
            WORKSPACE
          </p>

          <nav className="space-y-1.5">
            {navigation.map(({ to, label, icon: Icon }) => (
              <NavLink
                key={to}
                to={to}
                end={to === "/"}
                onClick={() => setOpen(false)}
                className={({ isActive }) =>
                  `flex items-center gap-3 rounded-lg
                   px-3 py-3 text-sm transition
                   ${
                     isActive
                       ? "bg-blue-600 font-semibold text-white"
                       : "text-slate-400 hover:bg-slate-800 hover:text-white"
                   }`
                }
              >
                <Icon size={19} />
                {label}
              </NavLink>
            ))}
          </nav>
        </div>

        <div className="mt-auto border-t border-slate-800 p-5">
          <div className="flex items-center gap-2 text-xs">
            <Circle
              size={9}
              fill="currentColor"
              className={
                connected
                  ? "text-emerald-400"
                  : "text-amber-400"
              }
            />

            <span className="text-slate-400">
              {loading
                ? "Connecting..."
                : connected
                ? "Backend connected"
                : "Backend unavailable"}
            </span>
          </div>

          <p className="mt-3 text-xs text-slate-600">
            Local development · v1.0
          </p>
        </div>
      </aside>

      <div className="lg:ml-64">
        <header className="sticky top-0 z-20 flex h-16
          items-center justify-between border-b
          border-slate-200 bg-white px-5 lg:px-8">
          <div className="flex items-center gap-3">
            <button
              className="lg:hidden"
              onClick={() => setOpen(!open)}
              aria-label="Toggle navigation"
            >
              {open ? <X /> : <Menu />}
            </button>

            <span className="text-sm text-slate-500">
              Financial Compliance Workspace
            </span>
          </div>

          <div className="flex items-center gap-3">
            <div className="hidden text-right sm:block">
              <p className="text-sm font-semibold">
                Finance Analyst
              </p>

              <p className="text-xs text-slate-500">
                Demo workspace
              </p>
            </div>

            <div className="flex h-9 w-9 items-center
              justify-center rounded-full bg-blue-100
              text-sm font-semibold text-blue-700">
              FA
            </div>
          </div>
        </header>

        <main className="mx-auto max-w-[1600px] p-5 lg:p-8">
          <Outlet />
        </main>
      </div>
    </div>
  );
}