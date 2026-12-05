"use client";
import { useEffect, useState } from "react"; import Link from "next/link"; import { usePathname, useRouter } from "next/navigation"; import { supabase } from "@/lib/supabase";
const NAV = [["/", "Overview"], ["/playground", "Playground"], ["/cache", "Cache Explorer"], ["/logs", "Request Logs"], ["/performance", "Performance"], ["/settings", "Settings"]];
export default function Shell({ children }: { children: React.ReactNode }) {
  const path = usePathname(), r = useRouter(); const [email, setEmail] = useState<string | null>(null), [open, setOpen] = useState(false);
  useEffect(() => { supabase.auth.getSession().then(({ data }) => data.session ? setEmail(data.session.user.email ?? "") : r.replace("/login")); }, [r]);
  if (email === null) return <p className="p-6" role="status">Loading…</p>;
  return <div className="md:flex min-h-screen">
    <aside className={`${open ? "block" : "hidden"} md:block w-full md:w-48 shrink-0 bg-white border-r border-pale`}><nav aria-label="Main" className="p-2 space-y-0.5">
      {NAV.map(([h, l]) => <Link key={h} href={h} onClick={() => setOpen(false)} aria-current={path === h ? "page" : undefined} className={`block px-3 py-1.5 rounded ${path === h ? "bg-pale font-medium" : "hover:bg-soft"}`}>{l}</Link>)}</nav></aside>
    <div className="flex-1 min-w-0"><header className="flex items-center gap-3 px-4 py-2 bg-white border-b border-pale">
      <button className="md:hidden btn2" aria-expanded={open} onClick={() => setOpen(!open)}>Menu</button><span className="font-semibold">DejaVu-AI</span><span className="hidden sm:inline text-ink/50">Ask once. Remember intelligently.</span>
      <span className="ml-auto text-ink/70 truncate">{email}</span><button className="btn2" onClick={async () => { await supabase.auth.signOut(); r.replace("/login"); }}>Log out</button></header>
      <main className="p-4 space-y-4 max-w-6xl">{children}</main></div></div>;
}
