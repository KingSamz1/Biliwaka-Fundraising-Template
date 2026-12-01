# Biliwaka MarketSpace — Fundraising Template

Reusable, multi-client fundraising website built with Python, Streamlit and Supabase.

## Included
- A central platform-owner dashboard to create client campaigns.
- A separate public fundraising page for every campaign.
- A private client dashboard.
- Configurable organisation name, campaign title, story, target, brand colours, logo, cover image and payment instructions.
- Pledge submission and administration.
- Manual payment recording and verification.
- Only verified payments count toward the public fundraising total.
- Tenant records are associated with a `fundraiser_id`.

## URL structure
- Platform administration: `/?platform=1`
- Public campaign: `/?client=your-campaign-slug`
- Client administration: `/?client=your-campaign-slug&admin=1`

## 1. Supabase setup
1. Create a Supabase project for this deployment.
2. Open its SQL Editor.
3. Run all statements from `schema.sql`.
4. Copy the project URL and the service-role secret key from the Supabase project API settings.

## 2. Generate the platform admin password hash
Run locally:
```bash
python -c "import bcrypt; print(bcrypt.hashpw(input('Platform password: ').encode(), bcrypt.gensalt()).decode())"
```
Keep the resulting hash; do not commit a plaintext admin password.

## 3. Configure Streamlit Secrets
Add in Streamlit Community Cloud > App > Settings > Secrets:
```toml
SUPABASE_URL = "https://YOUR_PROJECT.supabase.co"
SUPABASE_SERVICE_ROLE_KEY = "YOUR_SERVICE_ROLE_SECRET"
PLATFORM_ADMIN_PASSWORD_HASH = "YOUR_BCRYPT_HASH"
```
Never commit the real secrets file or reveal the service-role key in public code.

## 4. Deploy
1. Connect this GitHub repository to Streamlit Community Cloud.
2. Set the main file path to `app.py`.
3. Add the secrets from the previous step.
4. Deploy the app.
5. Open `?platform=1` and sign in using your platform admin password.
6. Create a campaign for each client. Set a unique slug and a separate client admin password.

## 5. Customise platform branding
Edit the `PLATFORM_BRANDING` dictionary near the top of `app.py`. Campaign-specific branding is configured in the platform dashboard.

## Important security and operational notes
- This is a reusable starter template, not a fully audited SaaS product.
- The Streamlit server uses the Supabase service-role key, which bypasses RLS. Keep it server-side and protect the Streamlit app configuration.
- This version logically separates tenants by `fundraiser_id`; it does not provision a physically separate database for each client.
- Client dashboard sign-in is a simple password-hash check. For larger deployments, replace it with Supabase Auth, MFA and properly managed user roles.
- Before production use, add rate limiting/CAPTCHA to public pledge forms, audit logs for administrative actions, stronger tenant-isolation checks, backups and tested restore procedures.
- Verify every Mobile Money or bank payment from the provider before marking it as verified. Never request a donor's Mobile Money PIN.
- For stronger tenant isolation, use separate Supabase projects per customer.

## Platform contact
Biliwaka MarketSpace  
Wasajja Road, Nalumunye, Kampala, Uganda  
WhatsApp or Call: 0793839816
