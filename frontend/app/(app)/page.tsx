"use client";
import { useApi } from "@/lib/api"; import { Metric, Badge, State, Panel, fmt } from "@/components/ui";
export default function Overview() {
  const { data: s, error, loading, reload } = useApi("/api/v1/stats"); if (loading || error) return <State loading={loading} error={error} retry={reload} />;
  return <><div className="grid grid-cols-2 md:grid-cols-4 gap-2">
    <Metric label="Total requests" value={s.total} /><Metric label="Cache hits" value={s.hits} /><Metric label="Cache misses" value={s.misses} sub={s.errors ? `${s.errors} errors` : undefined} /><Metric label="Hit rate" value={`${s.hit_rate}%`} />
    <Metric label="Avg latency" value={fmt.ms(s.avg_latency_ms)} sub={`hit ${fmt.ms(s.avg_hit_ms)} / miss ${fmt.ms(s.avg_miss_ms)}`} /><Metric label="API calls avoided" value={s.api_calls_avoided} /><Metric label="Est. cost saved" value={fmt.usd(s.cost_saved_usd)} sub="estimate from token usage" /><Metric label="Est. cost spent" value={fmt.usd(s.cost_spent_usd)} /></div>
    <Panel title="Recent requests">{s.recent.length === 0 ? <State empty="No requests yet. Send a prompt in the Playground." /> : <div className="overflow-x-auto"><table className="w-full"><thead><tr><th>Prompt</th><th>Status</th><th>Similarity</th><th>Latency</th><th>Time</th></tr></thead><tbody>
      {s.recent.map((l: any) => <tr key={l.id}><td className="max-w-xs truncate">{l.prompt}</td><td><Badge s={l.status} /></td><td className="font-mono">{fmt.sim(l.similarity)}</td><td>{fmt.ms(l.latency_ms)}</td><td>{fmt.time(l.created_at)}</td></tr>)}</tbody></table></div>}</Panel></>;
}
