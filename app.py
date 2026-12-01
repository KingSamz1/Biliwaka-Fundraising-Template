import os
import re
from datetime import datetime, timezone

import bcrypt
import pandas as pd
import streamlit as st
from supabase import Client, create_client

# ==============================================================
# BILIWAKA MARKETSPACE — MULTI-CLIENT FUNDRAISING STARTER
#
# Copy this repository for a new deployment, then customise:
#   1. .streamlit/secrets.toml
#   2. PLATFORM_BRANDING below
#   3. Your Supabase project by running schema.sql
#
# URL routing:
#   /?platform=1                 Platform owner dashboard
#   /?client=client-slug         Public campaign page
#   /?client=client-slug&admin=1 Client admin dashboard
# ==============================================================

st.set_page_config(
    page_title="Fundraising Platform",
    page_icon="🤝",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Change these defaults when white-labelling the platform.
PLATFORM_BRANDING = {
    "name": "Biliwaka MarketSpace",
    "tagline": "Digital fundraising, made simple.",
    "address": "Wasajja Road, Nalumunye, Kampala, Uganda",
    "contact": "0793839816",
    "primary": "#176B57",
    "accent": "#E8A838",
}

def secret(key, default=None):
    try:
        return st.secrets.get(key, default)
    except Exception:
        return os.getenv(key, default)

@st.cache_resource
def get_supabase() -> Client:
    url = secret("SUPABASE_URL")
    key = secret("SUPABASE_SERVICE_ROLE_KEY")
    if not url or not key:
        st.error("Add SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY to Streamlit Secrets.")
        st.stop()
    return create_client(url, key)

db = get_supabase()

def qparam(key, default=""):
    value = st.query_params.get(key, default)
    return value[0] if isinstance(value, list) else value

def slugify(value):
    value = re.sub(r"[^a-z0-9-]+", "-", (value or "").strip().lower())
    return re.sub(r"-+", "-", value).strip("-")

def ugx(amount):
    return f"UGX {int(amount or 0):,}"

def password_hash(password):
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

def password_ok(password, hashed):
    try:
        return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))
    except Exception:
        return False

def style(primary=None):
    p = primary or PLATFORM_BRANDING["primary"]
    st.markdown(f"""
    <style>
      .block-container {{max-width:1120px;padding-top:1.5rem;padding-bottom:3rem;}}
      .bm-hero {{
        background:linear-gradient(120deg,{p},#123B36);
        color:white;padding:2.2rem;border-radius:22px;margin:.5rem 0 1.2rem;
        box-shadow:0 12px 30px rgba(0,0,0,.12);
      }}
      .bm-hero h1 {{color:white;font-size:clamp(1.8rem,4vw,2.8rem);margin:0 0 .5rem;}}
      .bm-hero p {{color:rgba(255,255,255,.9);margin:.3rem 0;}}
      .bm-card {{
        border:1px solid var(--border-color);
        background:var(--secondary-background-color);
        border-radius:16px;padding:1rem 1.1rem;min-height:96px;
      }}
      .bm-label {{color:var(--secondary-text-color);font-size:.86rem;}}
      .bm-value {{font-size:1.4rem;font-weight:750;margin-top:.3rem;}}
      div.stButton>button[kind="primary"] {{background:{p};border-color:{p};}}
    </style>
    """, unsafe_allow_html=True)

def metric(label, value):
    st.markdown(
        f'<div class="bm-card"><div class="bm-label">{label}</div>'
        f'<div class="bm-value">{value}</div></div>',
        unsafe_allow_html=True,
    )

def campaign(slug):
    if not slug:
        return None
    result = (db.table("fundraisers").select("*")
              .eq("slug", slug).eq("is_active", True).limit(1).execute())
    return result.data[0] if result.data else None

def totals(fid):
    pledges = (db.table("pledges").select("id,pledged_amount")
               .eq("fundraiser_id", fid).execute().data or [])
    payments = (db.table("payments").select("id,amount")
                .eq("fundraiser_id", fid).eq("status", "verified")
                .execute().data or [])
    pledged = sum(int(x["pledged_amount"]) for x in pledges)
    received = sum(int(x["amount"]) for x in payments)
    return pledged, received, len(pledges), len(payments)

def render_hero(c):
    p = c.get("primary_color") or PLATFORM_BRANDING["primary"]
    style(p)
    logo = c.get("logo_url")
    if logo:
        st.image(logo, width=110)
    st.caption(f"{PLATFORM_BRANDING['name']} · Fundraising")
    st.markdown(
        f'<div class="bm-hero"><h1>{c["campaign_title"]}</h1>'
        f'<p><b>{c["organisation_name"]}</b> · {c.get("campaign_subtitle") or ""}</p>'
        f'<p>{c.get("story") or ""}</p></div>',
        unsafe_allow_html=True,
    )

def public_page(c):
    render_hero(c)
    pledged, received, supporters, verified = totals(c["id"])
    target = int(c["target_amount"])
    ratio = min(received / target, 1.0) if target else 0
    a, b, d = st.columns(3)
    with a: metric("Received", ugx(received))
    with b: metric("Fundraising target", ugx(target))
    with d: metric("Pledges", f"{supporters:,}")
    st.progress(ratio, text=f"{ratio*100:.1f}% of target reached")
    st.caption(f"{ugx(max(target-received,0))} remaining · Pledged: {ugx(pledged)}. Pledges are not counted as received funds.")
    st.divider()

    left, right = st.columns([1.1, .9], gap="large")
    with left:
        st.subheader("Make a pledge")
        with st.form("public_pledge", clear_on_submit=True):
            name = st.text_input("Full name *", max_chars=120)
            phone = st.text_input("Phone / WhatsApp *", max_chars=30)
            amount = st.number_input("Pledge amount (UGX) *", min_value=1000, value=10000, step=5000)
            message = st.text_area("Message (optional)", max_chars=500)
            consent = st.checkbox("I agree to be contacted about this pledge.")
            submit = st.form_submit_button("Submit pledge", type="primary", use_container_width=True)
        if submit:
            if not name.strip() or not phone.strip() or not consent:
                st.error("Enter your name and phone number, and confirm consent.")
            else:
                try:
                    db.table("pledges").insert({
                        "fundraiser_id": c["id"], "full_name": name.strip(),
                        "phone": phone.strip(), "pledged_amount": int(amount),
                        "message": message.strip() or None, "status": "pending",
                    }).execute()
                    st.success("Thank you. Your pledge has been recorded.")
                except Exception:
                    st.error("We could not record the pledge. Please contact the organiser.")
    with right:
        st.subheader("How to contribute")
        if c.get("payment_instructions"):
            st.info(c["payment_instructions"])
        if c.get("mtn_number"):
            st.write(f"**MTN Mobile Money:** {c['mtn_number']}")
        if c.get("airtel_number"):
            st.write(f"**Airtel Money:** {c['airtel_number']}")
        if c.get("cover_image_url"):
            st.image(c["cover_image_url"], use_container_width=True)
        st.caption("Payments count toward progress only after the campaign administrator verifies them.")
    st.divider()
    st.caption(
        f"Powered by {PLATFORM_BRANDING['name']} · "
        f"{PLATFORM_BRANDING['address']} · WhatsApp/Call: {PLATFORM_BRANDING['contact']}"
    )

def login(title, hash_value, state_key):
    if st.session_state.get(state_key):
        return True
    st.subheader(title)
    with st.form(f"login_{state_key}"):
        entered = st.text_input("Password", type="password")
        submit = st.form_submit_button("Sign in", type="primary")
    if submit:
        if password_ok(entered, hash_value):
            st.session_state[state_key] = True
            st.rerun()
        st.error("Incorrect password.")
    return False

def client_admin(c):
    key = f"client_admin_{c['id']}"
    if not login("Client administrator sign-in", c["admin_password_hash"], key):
        return
    st.title(f"Campaign dashboard · {c['organisation_name']}")
    if st.button("Sign out"):
        st.session_state.pop(key, None)
        st.rerun()

    pledged, received, n_pledges, n_payments = totals(c["id"])
    cols = st.columns(4)
    for col, label, val in zip(cols, ["Received","Pledged","Pledges","Verified payments"],
                               [ugx(received),ugx(pledged),str(n_pledges),str(n_payments)]):
        with col: metric(label, val)
    target = int(c["target_amount"])
    ratio = min(received / target, 1.0) if target else 0
    st.progress(ratio, text=f"{ratio*100:.1f}% of target")

    pledge_tab, payment_tab = st.tabs(["Pledges", "Payments"])
    with pledge_tab:
        rows = (db.table("pledges").select("*").eq("fundraiser_id",c["id"])
                .order("created_at", desc=True).execute().data or [])
        if rows:
            st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
            options = {f'{x["full_name"]} · {ugx(x["pledged_amount"])} · {x["id"]}':x["id"] for x in rows}
            selected = st.selectbox("Select pledge", ["—"]+list(options))
            if selected != "—":
                pid = options[selected]
                status = st.selectbox("Status", ["pending","contacted","fulfilled","cancelled"])
                if st.button("Update pledge"):
                    db.table("pledges").update({"status":status}).eq("id",pid).eq("fundraiser_id",c["id"]).execute()
                    st.success("Pledge updated."); st.rerun()
                if st.checkbox("Confirm permanent deletion of this pledge", key=f"confirm_pledge_{pid}"):
                    if st.button("Delete pledge", key=f"delete_pledge_{pid}"):
                        db.table("payments").delete().eq("pledge_id",pid).eq("fundraiser_id",c["id"]).execute()
                        db.table("pledges").delete().eq("id",pid).eq("fundraiser_id",c["id"]).execute()
                        st.success("Pledge and linked payment entries deleted."); st.rerun()
        else:
            st.info("No pledges yet.")

    with payment_tab:
        rows = (db.table("payments").select("*").eq("fundraiser_id",c["id"])
                .order("created_at",desc=True).execute().data or [])
        if rows:
            st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
        else:
            st.info("No payment records yet.")
        pledges = db.table("pledges").select("id,full_name,phone").eq("fundraiser_id",c["id"]).execute().data or []
        pmap = {f'{p["full_name"]} · {p["phone"]} · {p["id"]}':p["id"] for p in pledges}
        st.markdown("#### Record a payment")
        with st.form(f"record_payment_{c['id']}"):
            linked = st.selectbox("Link to pledge (optional)",["Not linked"]+list(pmap))
            payer = st.text_input("Payer name")
            phone = st.text_input("Payer phone")
            amount = st.number_input("Amount received (UGX)", min_value=1000, value=10000, step=5000)
            method = st.selectbox("Method",["MTN Mobile Money","Airtel Money","Bank","Cash","Other"])
            reference = st.text_input("Transaction reference")
            status = st.selectbox("Verification status",["verified","pending","rejected"])
            save = st.form_submit_button("Save payment",type="primary")
        if save:
            db.table("payments").insert({
                "fundraiser_id":c["id"],
                "pledge_id":None if linked=="Not linked" else pmap[linked],
                "payer_name":payer.strip() or None,"phone":phone.strip() or None,
                "amount":int(amount),"payment_method":method,
                "transaction_reference":reference.strip() or None,"status":status,
                "verified_at":datetime.now(timezone.utc).isoformat() if status=="verified" else None,
            }).execute()
            st.success("Payment saved."); st.rerun()
        if rows:
            paymap = {f'{r.get("payer_name") or "Unnamed"} · {ugx(r["amount"])} · {r["id"]}':r["id"] for r in rows}
            chosen = st.selectbox("Payment to delete",["—"]+list(paymap))
            if chosen != "—" and st.checkbox("Confirm permanent payment deletion",key=f"pay_confirm_{c['id']}"):
                if st.button("Delete payment"):
                    db.table("payments").delete().eq("id",paymap[chosen]).eq("fundraiser_id",c["id"]).execute()
                    st.success("Payment deleted."); st.rerun()

def platform_admin():
    master_hash = secret("PLATFORM_ADMIN_PASSWORD_HASH")
    if not master_hash:
        st.error("Set PLATFORM_ADMIN_PASSWORD_HASH in Streamlit Secrets.")
        return
    if not login("Biliwaka platform administrator", master_hash, "platform_admin"):
        return
    st.title(f"{PLATFORM_BRANDING['name']} · Platform dashboard")
    st.write("Create independent campaign workspaces for clients. Every campaign has its own ID, slug, target and records.")
    create_tab, manage_tab = st.tabs(["Create campaign","Manage campaigns"])
    with create_tab:
        with st.form("create_campaign"):
            organisation = st.text_input("Organisation / client name *")
            title = st.text_input("Campaign title *")
            subtitle = st.text_input("Subtitle")
            slug_value = st.text_input("URL slug",help="Example: alice-mugerwa")
            story = st.text_area("Campaign story")
            target = st.number_input("Fundraising target (UGX)",min_value=1000,value=10000000,step=100000)
            primary = st.color_picker("Primary colour",PLATFORM_BRANDING["primary"])
            accent = st.color_picker("Accent colour",PLATFORM_BRANDING["accent"])
            logo = st.text_input("Logo URL (optional)")
            cover = st.text_input("Cover image URL (optional)")
            mtn = st.text_input("MTN number")
            airtel = st.text_input("Airtel number")
            instructions = st.text_area("Payment instructions")
            admin_password = st.text_input("Client admin password (minimum 10 characters)",type="password")
            create = st.form_submit_button("Create client workspace",type="primary")
        if create:
            slug = slugify(slug_value or organisation)
            if not organisation.strip() or not title.strip() or not slug or len(admin_password)<10:
                st.error("Complete required fields and use an admin password of at least 10 characters.")
            else:
                try:
                    db.table("fundraisers").insert({
                        "organisation_name":organisation.strip(),"campaign_title":title.strip(),
                        "campaign_subtitle":subtitle.strip() or None,"slug":slug,
                        "story":story.strip() or None,"target_amount":int(target),
                        "primary_color":primary,"accent_color":accent,
                        "logo_url":logo.strip() or None,"cover_image_url":cover.strip() or None,
                        "mtn_number":mtn.strip() or None,"airtel_number":airtel.strip() or None,
                        "payment_instructions":instructions.strip() or None,
                        "admin_password_hash":password_hash(admin_password),"is_active":True,
                    }).execute()
                    st.success(f"Created. Public link: ?client={slug}  |  Admin link: ?client={slug}&admin=1")
                except Exception:
                    st.error("Could not create campaign. Check whether the slug is already in use.")
    with manage_tab:
        rows = (db.table("fundraisers").select("id,organisation_name,campaign_title,slug,target_amount,is_active,created_at")
                .order("created_at",desc=True).execute().data or [])
        if rows:
            st.dataframe(pd.DataFrame(rows),use_container_width=True,hide_index=True)
            mapping = {f'{r["organisation_name"]} · {r["slug"]}':r for r in rows}
            choice = st.selectbox("Campaign to manage",["—"]+list(mapping))
            if choice != "—":
                item = mapping[choice]
                active = st.toggle("Campaign active",value=bool(item["is_active"]))
                target = st.number_input("Target amount (UGX)",min_value=1000,value=int(item["target_amount"]),step=100000)
                if st.button("Save changes"):
                    db.table("fundraisers").update({"is_active":active,"target_amount":int(target)}).eq("id",item["id"]).execute()
                    st.success("Campaign updated."); st.rerun()
        else:
            st.info("No campaigns have been created.")

    st.caption(f'{PLATFORM_BRANDING["address"]} · WhatsApp/Call: {PLATFORM_BRANDING["contact"]}')

# Main routing
if qparam("platform") == "1":
    platform_admin()
else:
    client = campaign(qparam("client"))
    if not client:
        style()
        st.title(f'{PLATFORM_BRANDING["name"]} Fundraising')
        st.markdown("### A professional online fundraising page for every campaign.")
        st.write("Custom branding, fundraising targets, supporter pledges, verified payment tracking and private client dashboards.")
        st.info("Open a campaign using the unique public link provided by your platform administrator.")
        st.markdown(
            f'**{PLATFORM_BRANDING["name"]}**  \n{PLATFORM_BRANDING["tagline"]}  \n'
            f'{PLATFORM_BRANDING["address"]}  \nWhatsApp/Call: **{PLATFORM_BRANDING["contact"]}**'
        )
    elif qparam("admin") == "1":
        style(client.get("primary_color"))
        client_admin(client)
    else:
        public_page(client)
