"use client";
import { useState } from "react"; import { Bar, BarChart, CartesianGrid, Legend, Line, LineChart, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { api, useApi } from "@/lib/api"; import { Metric, State, Panel, fmt } from "@/components/ui";
const C = { grid: "#D5EAF8", accent: "#5B9BC5", ink: "#263746" };
const Chart = ({ title, children }: any) => <Panel title={title}><div className="h-56"><ResponsiveContainer>{children}</ResponsiveContainer></div></Panel>;
export default function Performance() {
  const [bucket, setBucket] = useState("day"); const { data, error, loading, reload } = useApi(`/api/v1/performance?bucket=${bucket}`);
  const [txt, setTxt] = useState(""), [bm, setBm] = useState<any>(null), [bErr, setBErr] = useState(""), [busy, setBusy] = useState(false);
  async function run() { setBusy(true); setBErr(""); setBm(null); try { setBm(await api("/api/v1/benchmark", { method: "POST", body: JSON.stringify({ prompts: txt.split("\n").map(s => s.trim()).filter(Boolean) }) })); } catch (e: any) { setBErr(e.message); } setBusy(false); }
  const ax = <><CartesianGrid stroke={C.grid} /><XAxis dataKey="bucket" fontSize={11} /><YAxis fontSize={11} /><Tooltip /><Legend /></>;
  return <><div className="flex items-center gap-2"><label htmlFor="b">Bucket</label><select id="b" className="in w-28" value={bucket} onChange={e => setBucket(e.target.value)}><option value="day">Daily</option><option value="hour">Hourly</option></select></div>
    <State loading={loading} error={error} retry={reload} />
    {data && (data.series.length === 0 ? <State empty="No data yet. Charts are computed from your stored requests." /> : <>
      <div className="grid grid-cols-2 md:grid-cols-4 gap-2"><Metric label="Avg hit latency" value={fmt.ms(data.summary.avg_hit_ms)} /><Metric label="Avg miss latency" value={fmt.ms(data.summary.avg_miss_ms)} /><Metric label="Hit rate" value={`${data.summary.hit_rate}%`} /><Metric label="Est. saved" value={fmt.usd(data.summary.cost_saved_usd)} /></div>
      <div className="grid md:grid-cols-2 gap-4">
        <Chart title="Latency: cached vs uncached (ms)"><LineChart data={data.series}>{ax}<Line dataKey="hit_ms" name="Hit" stroke={C.accent} dot={false} /><Line dataKey="miss_ms" name="Miss" stroke={C.ink} dot={false} /></LineChart></Chart>
        <Chart title="Request volume: hits vs misses"><BarChart data={data.series}>{ax}<Bar dataKey="hits" name="Hits" stackId="a" fill={C.accent} /><Bar dataKey="misses" name="Misses" stackId="a" fill={C.ink} /></BarChart></Chart>
        <Chart title="Estimated cost saved (USD)"><BarChart data={data.series}>{ax}<Bar dataKey="saved_usd" name="Saved" fill={C.accent} /></BarChart></Chart></div></>)}
    <Panel title="Benchmark: uncached vs semantic cache"><p className="mb-2 text-ink/70">One prompt per line (2–30). Includes paraphrases to see hits. Runs real OpenAI calls with your key: uncached baseline calls every prompt, cached run calls only on misses.</p>
      <textarea className="in h-28 mb-2" aria-label="Benchmark prompts" value={txt} onChange={e => setTxt(e.target.value)} /><button className="btn" onClick={run} disabled={busy || txt.split("\n").filter(s => s.trim()).length < 2}>{busy ? "Running…" : "Run benchmark"}</button>
      {bErr && <p role="alert" className="text-red-700 mt-2">{bErr}</p>}
      {bm && <table className="w-full mt-3"><thead><tr><th></th><th>Uncached</th><th>Semantic cache</th></tr></thead><tbody><tr><td>LLM calls</td><td>{bm.uncached.llm_calls}</td><td>{bm.cached.llm_calls}</td></tr><tr><td>Avg latency</td><td>{fmt.ms(bm.uncached.avg_latency_ms)}</td><td>{fmt.ms(bm.cached.avg_latency_ms)}</td></tr><tr><td>Hit rate</td><td>–</td><td>{bm.cached.hit_rate.toFixed(0)}%</td></tr><tr><td>Est. cost</td><td>{fmt.usd(bm.uncached.cost_usd)}</td><td>{fmt.usd(bm.cached.cost_usd)}</td></tr><tr><td><b>Est. saved</b></td><td colSpan={2}><b>{fmt.usd(bm.cost_saved_usd)}</b></td></tr></tbody></table>}</Panel></>;
}
