# Deployment checklist

- [ ] Create a dedicated Supabase project for this deployment.
- [ ] Run schema.sql.
- [ ] Generate a strong platform administrator password hash.
- [ ] Add Supabase URL, service-role key and platform password hash to Streamlit Secrets.
- [ ] Connect this repository to Streamlit Community Cloud.
- [ ] Set main file path to app.py.
- [ ] Deploy and open ?platform=1.
- [ ] Create a test campaign using a unique slug.
- [ ] Test a public pledge submission.
- [ ] Test admin sign-in and manual payment recording.
- [ ] Confirm only verified payments increase campaign progress.
- [ ] Test campaign A cannot show campaign B records.
- [ ] Remove test data before launching a live campaign.
- [ ] Confirm backups and recovery plan.
