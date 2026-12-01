# Biliwaka MarketSpace Fundraising Template

Reusable multi-client fundraising app built with Streamlit, Python and Supabase.

## Features
- Platform owner dashboard for creating client workspaces.
- Dedicated public campaign page and private client admin dashboard.
- Per-campaign branding, story, fundraising target, payment instructions, logo and cover image.
- Pledge capture, manual payment recording and payment verification.
- Only verified payments count toward the public fundraising total.
- Every pledge and payment is associated with a fundraiser ID.

## URL routes
- Platform dashboard: `?platform=1`
- Public campaign: `?client=campaign-slug`
- Client admin: `?client=campaign-slug&admin=1`

## Setup
1. Create a Supabase project.
2. Run `schema.sql` in Supabase SQL Editor.
3. Add Streamlit secrets: `SUPABASE_URL`, `SUPABASE_SERVICE_ROLE_KEY`, `PLATFORM_ADMIN_PASSWORD_HASH`.
4. Deploy `app.py` using Streamlit Community Cloud.
5. Open `?platform=1` and create your first client workspace.

Generate the platform password hash:
```bash
python -c "import bcrypt; print(bcrypt.hashpw(input('Password: ').encode(), bcrypt.gensalt()).decode())"
```

## Branding
Edit the `PLATFORM_BRANDING` dictionary near the top of `app.py` to customise the platform brand. Campaign-specific branding is configured in the platform dashboard.

## Files
- `app.py` — Streamlit application
- `schema.sql` — Supabase schema
- `requirements.txt` — dependencies
- `secrets.example.toml` — placeholder secrets only

## Security
This is a starter project, not a fully audited SaaS service. The service-role key bypasses RLS and must remain server-side in Streamlit Secrets. Tenant separation is implemented through fundraiser IDs and application query scoping. For stronger isolation, use a separate Supabase project per client. Before production use, add rate limiting/CAPTCHA, audit logs, MFA/Supabase Auth, backup/restore tests and automated tenant-isolation tests. Independently verify Mobile Money/bank receipts before marking a payment verified. Never request a donor's PIN.

## Biliwaka MarketSpace
Wasajja Road, Nalumunye, Kampala, Uganda  
WhatsApp or Call: 0793839816
