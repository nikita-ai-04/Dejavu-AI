"use client";
import { useCallback, useEffect, useState } from "react";
import { supabase } from "./supabase";
const BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
export async function api<T = any>(path: string, init: RequestInit = {}): Promise<T> {
  const { data } = await supabase.auth.getSession(); const ctl = new AbortController(); const t = setTimeout(() => ctl.abort(), 60000);
  try {
    const r = await fetch(BASE + path, { ...init, signal: ctl.signal, headers: { "Content-Type": "application/json", Authorization: `Bearer ${data.session?.access_token}`, ...init.headers } });
    if (!r.ok) { const b = await r.json().catch(() => ({})); throw new Error(typeof b.detail === "string" ? b.detail : `Request failed (${r.status})`); }
    return r.status === 204 ? (undefined as T) : r.json();
  } catch (e: any) { throw new Error(e.name === "AbortError" ? "Request timed out" : e.message === "Failed to fetch" ? "Cannot reach the API. Is the backend running?" : e.message); } finally { clearTimeout(t); }
}
export function useApi<T = any>(path: string) {
  const [data, setData] = useState<T | null>(null), [error, setError] = useState(""), [loading, setLoading] = useState(true);
  const reload = useCallback(() => { setLoading(true); api<T>(path).then(d => { setData(d); setError(""); }).catch(e => setError(e.message)).finally(() => setLoading(false)); }, [path]);
  useEffect(reload, [reload]); return { data, error, loading, reload };
}
