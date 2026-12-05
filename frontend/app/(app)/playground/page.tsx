"use client";
import { useState } from "react"; import { api } from "@/lib/api"; import { Badge, Panel, fmt } from "@/components/ui";
export default function Playground() {
  const [p, setP] = useState(""), [res, setRes] = useState<any>(null), [err, setErr] = useState(""), [busy, setBusy] = useState(false);
  async function send(e: React.FormEvent) { e.preventDefault(); setBusy(true); setErr(""); setRes(null); try { setRes(await api("/api/v1/prompt", { method: "POST", body: JSON.stringify({ prompt: p }) })); } catch (x: any) { setErr(x.message); } setBusy(false); }
  return <><Panel title="Prompt"><form onSubmit={send} className="space-y-2"><label className="sr-only" htmlFor="p">Prompt</label><textarea id="p" className="in h-28" required maxLength={8000} value={p} onChange={e => setP(e.target.value)} placeholder="Ask anything. Try a question, then rephrase it." /><button className="btn" disabled={busy || !p.trim()}>{busy ? "Running…" : "Submit"}</button></form></Panel>
    {err && <p role="alert" className="text-red-700">{err}</p>}
    {res && <Panel title="Result"><div className="flex flex-wrap items-center gap-x-5 gap-y-1 mb-3"><Badge s={res.status} /><span>Similarity <b className="font-mono">{fmt.sim(res.similarity)}</b></span><span>Latency <b>{fmt.ms(res.latency_ms)}</b></span><span>LLM call: <b>{res.llm_called ? "yes" : "no"}</b></span><span>Model: {res.model}</span>
      {res.status === "hit" ? <span>Est. saved <b>{fmt.usd(res.saved_usd)}</b></span> : <span>Cost <b>{fmt.usd(res.cost_usd)}</b> ({res.prompt_tokens}+{res.completion_tokens} tokens)</span>}</div>
      <p className="text-xs text-ink/60 mb-2">embed {fmt.ms(res.timings.embed_ms)} · vector search {fmt.ms(res.timings.search_ms)} · LLM {fmt.ms(res.timings.llm_ms)}{res.status === "hit" && res.matched_prompt ? ` · matched “${res.matched_prompt.slice(0, 80)}”` : ""}{res.status === "miss" && res.matched_prompt ? ` · nearest was below threshold: “${res.matched_prompt.slice(0, 60)}”` : ""}</p>
      <pre className="whitespace-pre-wrap bg-soft rounded p-3 font-sans">{res.response}</pre></Panel>}</>;
}
