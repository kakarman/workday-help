create table public.article_views (
 slug text primary key check (slug ~ '^[a-z0-9]+(-[a-z0-9]+)*$' and length(slug)<=120),
 views bigint not null default 0 check(views>=0)
);
alter table public.article_views enable row level security;
revoke all on public.article_views from anon, authenticated;
grant select, insert, update on public.article_views to service_role;
create table public.view_windows (
 bucket text primary key,
 expires_at timestamptz not null
);
create index view_windows_expiry_idx on public.view_windows(expires_at);
alter table public.view_windows enable row level security;
revoke all on public.view_windows from anon, authenticated;
grant select, insert, delete on public.view_windows to service_role;
create function public.record_article_view(p_slug text, p_bucket text)
returns bigint
language plpgsql security invoker set search_path = ''
as $$
declare accepted integer; total bigint;
begin
 if p_slug !~ '^[a-z0-9]+(-[a-z0-9]+)*$' or length(p_slug)>120 or p_bucket !~ '^[a-f0-9]{64}$' then
  raise exception 'Invalid view request';
 end if;
 delete from public.view_windows where expires_at < now();
 insert into public.view_windows(bucket,expires_at)
 values(p_bucket, now()+interval '1 minute') on conflict(bucket) do update
 set expires_at=excluded.expires_at where public.view_windows.expires_at <= now();
 get diagnostics accepted = row_count;
 if accepted=1 then
  insert into public.article_views(slug,views) values(p_slug,1)
  on conflict(slug) do update set views=public.article_views.views+1
  returning views into total;
 else
  select views into total from public.article_views where slug=p_slug;
 end if;
 return coalesce(total,0);
end;
$$;
revoke all on function public.record_article_view(text,text) from public,anon,authenticated;
grant execute on function public.record_article_view(text,text) to service_role;

