"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useState } from "react";
import {
  FilePlus2,
  History,
  Home,
  LayoutTemplate,
  Menu,
  Settings,
  X,
} from "lucide-react";

import { Logo } from "@/components/brand/Logo";
import { PlanCard } from "@/components/layout/PlanCard";

interface NavItem {
  label: string;
  href: string;
  icon: typeof Home;
  isActive: (pathname: string) => boolean;
}

const NAV_ITEMS: NavItem[] = [
  { label: "Inicio", href: "/", icon: Home, isActive: (p) => p === "/" },
  { label: "Nuevo documento", href: "/", icon: FilePlus2, isActive: () => false },
  { label: "Historial", href: "/history", icon: History, isActive: (p) => p.startsWith("/history") },
  {
    label: "Plantillas",
    href: "/templates",
    icon: LayoutTemplate,
    isActive: (p) => p.startsWith("/templates"),
  },
  { label: "Ajustes", href: "/settings", icon: Settings, isActive: (p) => p.startsWith("/settings") },
];

function NavLinks({ pathname, onNavigate }: { pathname: string; onNavigate?: () => void }) {
  return (
    <nav className="flex-1 space-y-1 px-3">
      {NAV_ITEMS.map(({ label, href, icon: Icon, isActive }) => {
        const active = isActive(pathname);
        return (
          <Link
            key={label}
            href={href}
            onClick={onNavigate}
            className={`flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm font-medium transition-all duration-200 ${
              active
                ? "bg-blue-500/15 text-blue-300 shadow-[0_0_24px_-8px_rgba(59,130,246,0.7)]"
                : "text-gray-400 hover:bg-white/5 hover:text-gray-100"
            }`}
          >
            <Icon className="h-[18px] w-[18px]" />
            {label}
          </Link>
        );
      })}
    </nav>
  );
}

function UserCard() {
  return (
    <div className="flex items-center gap-3 rounded-xl px-2 py-2">
      <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-gradient-to-br from-blue-500 to-blue-700 text-sm font-semibold text-white">
        U
      </div>
      <div className="min-w-0">
        <p className="truncate text-sm font-medium text-white">Usuario</p>
        <p className="truncate text-xs text-gray-500">Plan Gratuito</p>
      </div>
    </div>
  );
}

export function Sidebar() {
  const pathname = usePathname();
  const [mobileOpen, setMobileOpen] = useState(false);

  return (
    <>
      <header className="flex items-center justify-between border-b border-white/10 bg-[#05070d]/90 px-4 py-3 backdrop-blur-xl md:hidden">
        <Logo className="h-9 w-auto" />
        <button
          type="button"
          onClick={() => setMobileOpen(true)}
          className="rounded-lg p-2 text-gray-300 hover:bg-white/5"
          aria-label="Abrir navegación"
        >
          <Menu className="h-5 w-5" />
        </button>
      </header>

      {mobileOpen && (
        <div className="fixed inset-0 z-50 md:hidden">
          <div className="absolute inset-0 bg-black/60" onClick={() => setMobileOpen(false)} />
          <div className="relative flex h-full w-72 flex-col border-r border-white/10 bg-[#05070d]">
            <div className="flex items-center justify-between px-4 py-4">
              <Logo className="h-9 w-auto" />
              <button
                type="button"
                onClick={() => setMobileOpen(false)}
                className="rounded-lg p-2 text-gray-300 hover:bg-white/5"
                aria-label="Cerrar navegación"
              >
                <X className="h-5 w-5" />
              </button>
            </div>
            <NavLinks pathname={pathname} onNavigate={() => setMobileOpen(false)} />
            <div className="space-y-3 px-3 pb-5 pt-4">
              <PlanCard />
              <UserCard />
            </div>
          </div>
        </div>
      )}

      <aside className="hidden md:flex md:w-64 md:shrink-0 md:flex-col md:border-r md:border-white/10 md:bg-[#05070d]/80 md:backdrop-blur-xl">
        <div className="flex justify-center px-5 pb-6 pt-7">
          <Logo />
        </div>
        <NavLinks pathname={pathname} />
        <div className="space-y-3 px-3 pb-5 pt-4">
          <PlanCard />
          <UserCard />
        </div>
      </aside>
    </>
  );
}
