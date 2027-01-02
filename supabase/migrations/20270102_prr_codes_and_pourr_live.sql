-- Applied to Supabase on Jan 2, 2027.
-- 1) Invite codes start with PRR- (Pourr) instead of STG- (the old name, Stinge).
-- 2) POURR-LIVE: one shared code many people can use, for the pilot. Personal codes still work once.
--    It stops working after max_uses sign-ups, or when active is set to false.

alter table public.invites add column if not exists reusable boolean not null default false;
alter table public.invites add column if not exists max_uses int check (max_uses is null or max_uses > 0);
alter table public.invites add column if not exists uses int not null default 0;
alter table public.invites add column if not exists active boolean not null default true;

create or replace function public.join_stinge(
  invite_code text, p_role public.member_role, p_name text,
  accepted_terms boolean, accredited boolean default false
) returns setof public.invites
language plpgsql security definer set search_path = public as $$
declare
  inv invites;
  i int;
begin
  if auth.uid() is null then raise exception 'Please sign in first.'; end if;
  if exists (select 1 from profiles where id = auth.uid()) then raise exception 'You already have a profile.'; end if;
  if not accepted_terms then raise exception 'You need to agree to the Terms of Service.'; end if;
  if p_role = 'investor' and not accredited then raise exception 'Investors must confirm accredited status.'; end if;

  select * into inv from invites where code = upper(trim(invite_code)) for update;
  if not found or not inv.active then raise exception 'That invite code is not valid.'; end if;
  if inv.reusable then
    if inv.max_uses is not null and inv.uses >= inv.max_uses then raise exception 'That invite code is full. Ask someone on Pourr for their personal code.'; end if;
  elsif inv.used_by is not null then
    raise exception 'That invite code is not valid.';
  end if;

  insert into profiles (id, role, name, invited_by, tos_accepted_at, accredited_confirmed_at)
  values (auth.uid(), p_role, trim(p_name), inv.created_by, now(), case when p_role = 'investor' then now() end);

  if p_role = 'investor' then insert into investor_details (user_id) values (auth.uid()); end if;

  if inv.reusable then
    update invites set uses = uses + 1 where code = inv.code;
  else
    update invites set used_by = auth.uid(), used_at = now(), uses = 1 where code = inv.code;
  end if;

  for i in 1..3 loop
    insert into invites (code, created_by)
    values ('PRR-' || upper(substr(replace(gen_random_uuid()::text, '-', ''), 1, 8)), auth.uid());
  end loop;

  return query select * from invites where created_by = auth.uid() order by created_at;
end $$;

create or replace function public.admin_make_invites(how_many int default 5) returns setof public.invites
language plpgsql security definer set search_path = public as $$
declare i int;
begin
  if not public.is_admin() then raise exception 'Admins only.'; end if;
  for i in 1..least(greatest(how_many,1),50) loop
    return query insert into invites (code, created_by)
      values ('PRR-' || upper(substr(replace(gen_random_uuid()::text, '-', ''), 1, 8)), null) returning *;
  end loop;
end $$;

-- Unused old-style codes switch to the new prefix (used ones keep their history).
update public.invites set code = 'PRR-' || substr(code, 5) where code like 'STG-%' and used_by is null;

-- The shared pilot code, from "the Pourr team". Capped at 50 sign-ups to start.
insert into public.invites (code, created_by, reusable, max_uses)
values ('POURR-LIVE', null, true, 50)
on conflict (code) do update set reusable = true, active = true, max_uses = excluded.max_uses;
