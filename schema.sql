-- Biliwaka MarketSpace: multi-client fundraising database
-- Run this once in the Supabase SQL Editor for this deployment.

create extension if not exists pgcrypto;

create table if not exists public.fundraisers (
  id uuid primary key default gen_random_uuid(),
  organisation_name text not null,
  campaign_title text not null,
  campaign_subtitle text,
  slug text not null unique,
  story text,
  target_amount bigint not null check (target_amount > 0),
  primary_color text not null default '#176B57',
  accent_color text not null default '#E8A838',
  logo_url text,
  cover_image_url text,
  mtn_number text,
  airtel_number text,
  payment_instructions text,
  admin_password_hash text not null,
  is_active boolean not null default true,
  created_at timestamptz not null default now()
);

create table if not exists public.pledges (
  id uuid primary key default gen_random_uuid(),
  fundraiser_id uuid not null references public.fundraisers(id) on delete cascade,
  full_name text not null,
  phone text not null,
  pledged_amount bigint not null check (pledged_amount > 0),
  message text,
  status text not null default 'pending'
    check (status in ('pending','contacted','fulfilled','cancelled')),
  created_at timestamptz not null default now()
);

create table if not exists public.payments (
  id uuid primary key default gen_random_uuid(),
  fundraiser_id uuid not null references public.fundraisers(id) on delete cascade,
  pledge_id uuid references public.pledges(id) on delete set null,
  payer_name text,
  phone text,
  amount bigint not null check (amount > 0),
  payment_method text not null,
  transaction_reference text,
  status text not null default 'pending'
    check (status in ('pending','verified','rejected')),
  verified_at timestamptz,
  created_at timestamptz not null default now()
);

create index if not exists idx_pledges_fundraiser_id on public.pledges(fundraiser_id);
create index if not exists idx_payments_fundraiser_id on public.payments(fundraiser_id);
create index if not exists idx_payments_status on public.payments(fundraiser_id,status);

alter table public.fundraisers enable row level security;
alter table public.pledges enable row level security;
alter table public.payments enable row level security;

-- Only the server uses the privileged service_role key.
revoke all on public.fundraisers, public.pledges, public.payments from anon, authenticated;
grant select, insert, update, delete on public.fundraisers, public.pledges, public.payments to service_role;
