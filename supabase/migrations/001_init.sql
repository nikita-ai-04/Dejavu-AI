create table public.user_settings (user_id uuid primary key references auth.users on delete cascade, similarity_threshold real not null default 0.85 check (similarity_threshold between 0.5 and 1), ttl_hours int not null default 24 check (ttl_hours between 0 and 8760), model text not null default 'gpt-4o-mini');
create table public.request_logs (id uuid primary key default gen_random_uuid(), user_id uuid not null references auth.users on delete cascade, prompt text not null, status text not null check (status in ('hit','miss','error')), similarity real, latency_ms real not null default 0, model text, llm_called boolean not null default false, prompt_tokens int default 0, completion_tokens int default 0, cost_usd numeric(12,6) default 0, saved_usd numeric(12,6) default 0, matched_entry_id text, error text, created_at timestamptz not null default now());
create index on public.request_logs (user_id, created_at desc);
create table public.user_secrets (user_id uuid primary key references auth.users on delete cascade, openai_key_enc text not null);
alter table public.user_settings enable row level security; alter table public.request_logs enable row level security; alter table public.user_secrets enable row level security;
create policy own_settings on public.user_settings for all using (auth.uid() = user_id) with check (auth.uid() = user_id);
create policy own_logs_read on public.request_logs for select using (auth.uid() = user_id);
create policy own_logs_insert on public.request_logs for insert with check (auth.uid() = user_id);
-- user_secrets: RLS on, no policies => unreachable with anon/user tokens; only the backend service key reads it.
