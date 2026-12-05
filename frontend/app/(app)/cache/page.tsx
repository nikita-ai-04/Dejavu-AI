"use client";
import { useState } from "react"; import { api, useApi } from "@/lib/api"; import { State, Panel, fmt } from "@/components/ui";
export default function CacheExplorer() {
  const [q, setQ] = useState(""), [page, setPage] = useState(1), [open, setOpen] = useState<string | null>(null);
  const { data, error, loading, reload } = useApi(`/api/v1/cache?q=${encodeURIComponent(q)}&page=${page}&size=15`);
  const del = async (id: string) => { await api(`/api/v1/cache/${id}`, { method: "DELETE" }); reload(); };
  const clear = async () => { if (confirm("Delete ALL cached entries?")) { await api("/api/v1/cache", { method: "DELETE" }); reload(); } };
  return <Panel title="Cache Explorer"><div className="flex gap-2 mb-3"><input className="in" aria-label="Search cache" placeholder="Search prompts and responses" value={q} onChange={e => { setQ(e.target.value); setPage(1); }} /><button className="btn2 whitespace-nowrap" onClick={clear}>Clear cache</button></div>
    <State loading={loading} error={error} retry={reload} />{data && (data.items.length === 0 ? <State empty="No cache entries." /> : <div className="overflow-x-auto"><table className="w-full"><thead><tr><th>Prompt</th><th>Model</th><th>Created</th><th>Expires</th><th></th></tr></thead><tbody>
      {data.items.map((e: any) => [<tr key={e.id}><td className="max-w-sm truncate">{e.prompt}</td><td>{e.model}</td><td>{fmt.time(new Date(e.created_at * 1000).toISOString())}</td><td>{e.expires_at ? fmt.time(new Date(e.expires_at * 1000).toISOString()) : "never"}</td>
        <td className="whitespace-nowrap"><button className="underline mr-3" aria-expanded={open === e.id} onClick={() => setOpen(open === e.id ? null : e.id)}>Inspect</button><button className="underline text-red-700" onClick={() => del(e.id)}>Delete</button></td></tr>,
        open === e.id && <tr key={e.id + "d"}><td colSpan={5} className="bg-soft"><b>Prompt</b><p className="mb-2 whitespace-pre-wrap">{e.prompt}</p><b>Response</b><p className="whitespace-pre-wrap">{e.response}</p><p className="mt-2 text-xs text-ink/60">{e.prompt_tokens}+{e.completion_tokens} tokens · original cost {fmt.usd(e.cost_usd)}</p></td></tr>])}</tbody></table></div>)}
    {data && <Pager page={page} setPage={setPage} total={data.total} size={15} />}</Panel>;
}
 function Pager({ page, setPage, total, size }: any) { const last = Math.max(1, Math.ceil(total / size)); return <div className="flex items-center gap-2 mt-3"><button className="btn2" disabled={page <= 1} onClick={() => setPage(page - 1)}>Prev</button><span>Page {page} of {last} · {total} total</span><button className="btn2" disabled={page >= last} onClick={() => setPage(page + 1)}>Next</button></div>; }
