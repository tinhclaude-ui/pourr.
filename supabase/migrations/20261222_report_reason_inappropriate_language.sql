-- Adds "Inappropriate language" as a report reason.
-- Applied to Supabase on Dec 27, 2026.
alter table public.reports drop constraint if exists reports_reason_check;
alter table public.reports add constraint reports_reason_check
  check (reason in ('fake_profile','false_information','harassment','inappropriate_language','scam','spam','other'));
