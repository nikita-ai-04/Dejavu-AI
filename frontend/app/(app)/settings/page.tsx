"use client";
import { useEffect, useState } from "react"; import { api, useApi } from "@/lib/api"; import { State, Panel } from "@/components/ui";
export default function Settings() {
  const { data, error, loading, reload } = useApi("/api/v1/settings"); const [f, setF] = useState<any>(null), [key, setKey] = useState(""), [msg, setMsg] = useState(""), [err, setErr] = useState("");
  useEffect(() => { if (data) setF({ similarity_threshold: data.similarity_threshold, ttl_hours: data.ttl_hours, model: data.model }); }, [data]);
  async function save(e: React.FormEvent) { e.preventDefault(); setMsg(""); setErr(""); try { await api("/api/v1/settings", { method: "PUT", body: JSON.stringify({ ...f, ...(key ? { api_key: key } : {}) }) }); setKey(""); setMsg("Saved."); reload(); } catch (x: any) { setErr(x.message); } }
  if (loading || error || !f) return <State loading={loading} error={error} retry={reload} />;
  return <Panel title="Settings"><form onSubmit={save} className="space-y-4 max-w-lg">
    <label className="block">OpenAI API key <span className="text-ink/60">({data.has_api_key ? "a key is stored" : "none stored"}; write-only, encrypted on the server)</span><input className="in mt-1 font-mono" type="password" autoComplete="off" placeholder="sk-…" value={key} onChange={e => setKey(e.target.value)} /></label>
    <label className="block">Model<select className="in mt-1" value={f.model} onChange={e => setF({ ...f, model: e.target.value })}>{data.models.map((m: string) => <option key={m}>{m}</option>)}</select></label>
    <label className="block">Similarity threshold: <b>{f.similarity_threshold.toFixed(2)}</b><input className="w-full" type="range" min="0.5" max="1" step="0.01" value={f.similarity_threshold} onChange={e => setF({ ...f, similarity_threshold: +e.target.value })} /><span className="text-xs text-ink/60">Higher = stricter matches, fewer hits.</span></label>
    <label className="block">Cache TTL (hours, 0 = never expires)<input className="in mt-1" type="number" min={0} max={8760} value={f.ttl_hours} onChange={e => setF({ ...f, ttl_hours: +e.target.value })} /></label>
    <p className="text-xs text-ink/60">TTL applies to entries created after the change. Embeddings: all-MiniLM-L6-v2 (local). API: {process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000"}</p>
    <button className="btn">Save settings</button>{msg && <p role="status">{msg}</p>}{err && <p role="alert" className="text-red-700">{err}</p>}</form></Panel>;
}
