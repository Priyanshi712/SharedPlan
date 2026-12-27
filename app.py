import datetime as dt

import plotly.graph_objects as go
import streamlit as st


st.set_page_config(page_title="SharedPlan", page_icon="SP", layout="centered")

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
:root { --purple:#6C5CE7; --lavender:#EDE9FE; --mint:#10B981; --navy:#1E293B; --orange:#F59E0B; }
html, body, [class*="css"] { font-family:'Inter', sans-serif; color:var(--navy); }
.stApp { background:#F8F9FC; }
.block-container {max-width:980px; padding-top:1.1rem; padding-bottom:2.5rem;}
header[data-testid="stHeader"] { background:transparent; }
div[data-testid="stMetric"] {background:#fff; border:1px solid #EEF0F5; border-radius:16px; padding:14px; box-shadow:0 5px 18px rgba(30,41,59,.055); transition:.2s ease;}
div[data-testid="stMetric"]:hover { transform:translateY(-2px); box-shadow:0 8px 22px rgba(30,41,59,.09);}
div[data-testid="stMetricLabel"] {font-size:.78rem!important; color:#64748B!important;}
div[data-testid="stMetricValue"] {font-size:1.35rem!important; color:var(--navy)!important;}
.sp-card {background:#fff; border:1px solid #EEF0F5; border-radius:16px; padding:18px; margin-bottom:12px; box-shadow:0 5px 18px rgba(30,41,59,.055);}
.sp-title {font-size:1.1rem; font-weight:700; color:var(--navy);}
.sp-muted {color:#64748B; font-size:.86rem;}
.subscription-card {background:linear-gradient(135deg,#7467ED 0%,#563FC7 100%); color:white; border-radius:20px; padding:22px; box-shadow:0 14px 30px rgba(108,92,231,.22); margin:8px 0 18px;}
.subscription-card .sp-muted {color:#EAE7FF;}
.canva-icon {width:48px;height:48px;border-radius:14px;background:#fff;color:#6C5CE7;display:grid;place-items:center;font-weight:800;font-size:1.25rem;box-shadow:0 5px 12px rgba(30,41,59,.12);}
.profile-row {display:flex;align-items:center;gap:12px;}
.avatar {width:42px;height:42px;border-radius:50%;display:grid;place-items:center;background:var(--lavender);color:var(--purple);font-weight:700;border:2px solid white;box-shadow:0 3px 10px rgba(30,41,59,.12);}
.greeting {font-size:1.55rem;font-weight:700;margin:0;}
.tagline {color:#64748B;font-size:.86rem;margin-top:2px;}
.badge {display:inline-block;padding:5px 10px;border-radius:999px;font-size:.72rem;font-weight:700;}
.badge-paid,.badge-active {background:#D1FAE5;color:#047857;}
.badge-pending {background:#FEF3C7;color:#B45309;}
.badge-cancelled {background:#FEE2E2;color:#B91C1C;}
.insight {background:#F1FDF8;border:1px solid #BCEED9;border-radius:16px;padding:16px;}
.renewal-ring {height:8px;background:#ECEEF4;border-radius:99px;overflow:hidden;margin-top:8px;}
.renewal-ring div {height:100%;background:var(--purple);border-radius:99px;}
.timeline {border-left:2px solid #DDDDFC;margin:8px 0 8px 8px;padding-left:18px;}
.timeline-item {position:relative;margin:0 0 14px;font-size:.86rem;color:#475569;}
.timeline-item:before {content:'';position:absolute;left:-23px;top:4px;width:8px;height:8px;border-radius:50%;background:var(--mint);}
.footer{text-align:center;color:#94A3B8;font-size:.78rem;margin-top:24px;}
.stButton>button {border-radius:11px; border:1px solid #E5E7EB; transition:.18s ease;}
.stButton>button:hover {border-color:var(--purple)!important;color:var(--purple)!important;transform:translateY(-1px);}
div[role="radiogroup"] {background:white;border:1px solid #EEF0F5;border-radius:12px;padding:5px;}
@media (max-width:700px){.block-container{padding-left:.8rem;padding-right:.8rem}.greeting{font-size:1.35rem}.subscription-card{padding:18px}}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


def initial_state():
    renewal = dt.date.today() + dt.timedelta(days=3)
    return {
        "screen": "Dashboard",
        "subscription_name": "Canva Pro",
        "monthly_cost": 500,
        "renewal_date": renewal,
        "usage_ananya": 2,
        "usage_riya": 6,
        "split_method": "Usage-Based",
        "confirmed_method": "Usage-Based",
        "ananya_contribution": 125,
        "riya_contribution": 375,
        "payment_status": "Pending",
        "reminder": "",
        "history": ["Initial payment: ₹500 paid by Ananya Sen"],
        "renewal_status": "Active",
        "cancellation_request": "None",
        "provider_verified": False,
        "cancel_confirmed": False,
        "repayment_celebrated": False,
    }


def ensure_state():
    for key, value in initial_state().items():
        if key not in st.session_state:
            st.session_state[key] = value


def reset_demo():
    for key, value in initial_state().items():
        st.session_state[key] = value
    st.rerun()


def split_amounts(cost, a_usage, r_usage, method):
    cost = float(cost)
    if method == "Equal":
        a = cost / 2
        r = cost - a
    elif a_usage + r_usage > 0:
        total = a_usage + r_usage
        a = cost * a_usage / total
        r = cost - a
    else:
        a = cost / 2
        r = cost - a
    return round(a, 2), round(r, 2)


ensure_state()

screens = ["Dashboard", "Usage & Split", "Payments", "Renewal", "Confirmation"]
st.markdown(
    '<div class="profile-row"><div class="avatar">AS</div><div>'
    '<div style="font-size:.72rem;font-weight:700;color:#6C5CE7;letter-spacing:.08em">SHAREDPLAN</div>'
    '<div class="greeting">Hey, Ananya!</div><div class="tagline">Share smarter. Spend fairly.</div></div></div>',
    unsafe_allow_html=True,
)
nav = st.radio(
    "Navigation",
    screens,
    index=screens.index(st.session_state.screen),
    horizontal=True,
    label_visibility="collapsed",
)
st.session_state.screen = nav


if nav == "Dashboard":
    st.subheader("Welcome, Ananya")
    days_left = max((st.session_state.renewal_date - dt.date.today()).days, 0)
    outstanding = st.session_state.riya_contribution if st.session_state.payment_status != "Paid" else 0
    charge = "₹0" if st.session_state.renewal_status == "Cancelled" else f"₹{st.session_state.monthly_cost:,.0f}"
    status_class = "cancelled" if st.session_state.renewal_status == "Cancelled" else "active"
    st.markdown(
        f'<div class="subscription-card"><div class="profile-row">'
        f'<div class="canva-icon">C</div><div><div style="font-size:1.15rem;font-weight:700">{st.session_state.subscription_name}</div>'
        f'<div class="sp-muted">Ananya Sen + Riya Sharma</div></div></div>'
        f'<div style="margin-top:22px;font-size:.78rem;opacity:.8">Monthly expense</div>'
        f'<div style="font-size:2rem;font-weight:700">{charge}</div>'
        f'<div style="display:flex;justify-content:space-between;margin-top:16px;font-size:.78rem">'
        f'<span>Renews {st.session_state.renewal_date.strftime("%d %b")}</span>'
        f'<span class="badge badge-{status_class}">{st.session_state.renewal_status}</span></div></div>',
        unsafe_allow_html=True,
    )
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("₹ Monthly", charge)
    c2.metric("◎ Your share", f"₹{st.session_state.ananya_contribution:,.0f}")
    c3.metric("↗ Pending", f"₹{outstanding:,.0f}")
    c4.metric("◷ Renewal", f"{days_left} days")

    b1, b2, b3, b4 = st.columns(4)
    if b1.button("Manage Subscription", use_container_width=True):
        st.session_state.screen = "Dashboard"
        st.session_state.editing = True
    if b2.button("Split Payment", use_container_width=True):
        st.session_state.screen = "Usage & Split"
        st.rerun()
    if b3.button("View Payments", use_container_width=True):
        st.session_state.screen = "Payments"
        st.rerun()
    if b4.button("Manage Renewal", use_container_width=True):
        st.session_state.screen = "Renewal"
        st.rerun()
    if st.button("Reset Demo"):
        reset_demo()

    usage_total = st.session_state.usage_ananya + st.session_state.usage_riya
    if usage_total:
        a_pct = st.session_state.usage_ananya / usage_total * 100
        r_pct = st.session_state.usage_riya / usage_total * 100
    else:
        a_pct = r_pct = 50
    left, right = st.columns([1.25, 1])
    with left:
        st.markdown("**Usage mix**")
        fig = go.Figure(go.Pie(
            labels=["Ananya", "Riya"], values=[a_pct, r_pct], hole=.68,
            marker=dict(colors=["#6C5CE7", "#EDE9FE"]),
            textinfo="percent", hovertemplate="%{label}: %{percent}<extra></extra>",
        ))
        fig.update_layout(margin=dict(l=10,r=10,t=10,b=10), height=210, showlegend=True,
                          legend=dict(orientation="h",y=-0.12), paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        equal_a = st.session_state.monthly_cost / 2
        usage_a, _ = split_amounts(st.session_state.monthly_cost,
                                   st.session_state.usage_ananya, st.session_state.usage_riya,
                                   "Usage-Based")
        saving = max(equal_a - usage_a, 0)
        st.markdown(
            f'<div class="insight"><b>Smart insight</b><div style="font-size:1.35rem;font-weight:700;color:#047857;margin-top:8px">'
            f'₹{saving:,.0f} saved</div><div class="sp-muted">for Ananya with usage-based splitting</div></div>',
            unsafe_allow_html=True,
        )
        progress = min(days_left / 30, 1)
        st.markdown(
            f'<div class="sp-card"><b>Renewal countdown</b><div class="sp-muted">{days_left} days remaining</div>'
            f'<div class="renewal-ring"><div style="width:{progress:.0%}"></div></div></div>',
            unsafe_allow_html=True,
        )

    if st.session_state.get("editing", False):
        with st.expander("Edit subscription", expanded=True):
            name = st.text_input("Subscription name", st.session_state.subscription_name)
            amount = st.number_input("Monthly amount", min_value=1, value=int(st.session_state.monthly_cost), step=1)
            renewal = st.date_input("Renewal date", st.session_state.renewal_date)
            if st.button("Save subscription"):
                st.session_state.subscription_name = name.strip() or "Subscription"
                st.session_state.monthly_cost = int(amount)
                st.session_state.renewal_date = renewal
                st.session_state.editing = False
                st.rerun()


elif nav == "Usage & Split":
    st.subheader("Usage & bill splitting")
    st.caption("Enter usage days for each member.")
    a_usage = st.number_input("Ananya usage (days)", min_value=0, value=int(st.session_state.usage_ananya), step=1)
    r_usage = st.number_input("Riya usage (days)", min_value=0, value=int(st.session_state.usage_riya), step=1)
    cost = st.session_state.monthly_cost
    equal_a, equal_r = split_amounts(cost, a_usage, r_usage, "Equal")
    usage_a, usage_r = split_amounts(cost, a_usage, r_usage, "Usage-Based")
    st.markdown("**Equal Split**")
    st.write(f"Ananya: ₹{equal_a:,.0f} · Riya: ₹{equal_r:,.0f}")
    st.markdown("**Usage-Based Split**")
    st.write(f"Ananya: ₹{usage_a:,.0f} · Riya: ₹{usage_r:,.0f}")
    chart_total = a_usage + r_usage
    chart_a = a_usage / chart_total * 100 if chart_total else 50
    chart_r = r_usage / chart_total * 100 if chart_total else 50
    fig = go.Figure(go.Pie(
        labels=["Ananya", "Riya"], values=[chart_a, chart_r], hole=.68,
        marker=dict(colors=["#6C5CE7", "#EDE9FE"]),
        textinfo="percent", hovertemplate="%{label}: %{percent}<extra></extra>",
    ))
    fig.update_layout(margin=dict(l=10,r=10,t=10,b=10), height=230, showlegend=True,
                      legend=dict(orientation="h",y=-0.12), paper_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, use_container_width=True)
    equal_a = cost / 2
    if chart_total:
        usage_saving = max(equal_a - usage_a, 0)
    else:
        usage_saving = 0
    st.markdown(
        f'<div class="insight"><b>Smart insight</b><div style="margin-top:6px">Usage-based could save Ananya '
        f'<b>₹{usage_saving:,.0f}</b> compared with equal splitting.</div></div>',
        unsafe_allow_html=True,
    )
    if a_usage + r_usage == 0:
        st.warning("Both usage values are zero. Equal splitting will be used.")
    total = a_usage + r_usage
    if total:
        st.progress(min(a_usage / total, 1.0), text=f"Ananya {a_usage / total:.0%}")
        st.progress(min(r_usage / total, 1.0), text=f"Riya {r_usage / total:.0%}")
    method = st.radio("Select split", ["Equal", "Usage-Based"], horizontal=True,
                      index=0 if st.session_state.split_method == "Equal" else 1)
    if st.button("Confirm Split", type="primary"):
        if a_usage < 0 or r_usage < 0:
            st.error("Usage cannot be negative.")
        else:
            a, r = split_amounts(cost, a_usage, r_usage, method)
            st.session_state.usage_ananya = int(a_usage)
            st.session_state.usage_riya = int(r_usage)
            st.session_state.split_method = method
            st.session_state.confirmed_method = "Equal" if total == 0 else method
            st.session_state.ananya_contribution = a
            st.session_state.riya_contribution = r
            if st.session_state.payment_status != "Paid":
                st.session_state.outstanding = r
            st.success(f"Confirmed {st.session_state.confirmed_method} split: ₹{a:,.0f} / ₹{r:,.0f}.")


elif nav == "Payments":
    st.subheader("Payment tracker")
    outstanding = 0 if st.session_state.payment_status == "Paid" else st.session_state.riya_contribution
    payment_badge = "paid" if st.session_state.payment_status == "Paid" else "pending"
    st.markdown(
        f'<div class="sp-card"><div class="sp-title">{st.session_state.subscription_name}</div>'
        f'<div>Total: ₹{st.session_state.monthly_cost:,.0f}</div>'
        f'<div>Paid by owner (Ananya): ₹{st.session_state.monthly_cost:,.0f}</div>'
        f'<div>Owed by Riya: ₹{outstanding:,.0f}</div>'
        f'<div>Status: <span class="badge badge-{payment_badge}">{st.session_state.payment_status}</span></div></div>',
        unsafe_allow_html=True,
    )
    if st.session_state.reminder:
        st.info(st.session_state.reminder)
    c1, c2, c3 = st.columns(3)
    if c1.button("Send Reminder"):
        st.session_state.reminder = "Simulated reminder sent to Riya Sharma."
        st.rerun()
    if c2.button("Mark Payment as Received", disabled=st.session_state.payment_status == "Paid"):
        st.session_state.payment_status = "Paid"
        st.session_state.history.append("Simulated repayment marked received from Riya")
        if not st.session_state.repayment_celebrated:
            st.session_state.repayment_celebrated = True
            st.balloons()
        st.success("Payment marked as received.")
        st.rerun()
    if c3.button("View Payment History"):
        st.session_state.show_history = not st.session_state.get("show_history", False)
    if st.session_state.get("show_history", False):
        st.markdown("**Payment history**")
        timeline = "".join(f'<div class="timeline-item">{item}</div>' for item in reversed(st.session_state.history))
        st.markdown(f'<div class="timeline">{timeline}</div>', unsafe_allow_html=True)


elif nav == "Renewal":
    st.subheader("Renewal management")
    renewal_days = max((st.session_state.renewal_date-dt.date.today()).days,0)
    renewal_badge = "cancelled" if st.session_state.renewal_status == "Cancelled" else "active"
    st.markdown(
        f'<div class="sp-card"><div class="sp-title">{st.session_state.subscription_name}</div>'
        f'<div>Renewal: {st.session_state.renewal_date.strftime("%d %b %Y")}</div>'
        f'<div>Days remaining: {renewal_days}</div>'
        f'<div class="renewal-ring"><div style="width:{min(renewal_days/30,1):.0%}"></div></div>'
        f'<div style="margin-top:10px">Status: <span class="badge badge-{renewal_badge}">{st.session_state.renewal_status}</span></div></div>',
        unsafe_allow_html=True,
    )
    if st.session_state.renewal_status == "Cancelled":
        st.success("Subscription is cancelled.")
    elif st.session_state.cancellation_request == "Requested":
        st.warning("Waiting for subscription partner's approval.")
        if st.button("Switch to Riya's view"):
            st.session_state.partner_view = True
            st.rerun()
    elif st.session_state.cancellation_request == "Approved":
        st.session_state.screen = "Confirmation"
        st.rerun()

    if not st.session_state.get("partner_view", False):
        c1, c2 = st.columns(2)
        if c1.button("Continue Subscription"):
            st.session_state.cancellation_request = "None"
            st.session_state.renewal_status = "Active"
            st.success("Subscription will continue.")
        if c2.button("Request Cancellation"):
            st.session_state.cancellation_request = "Requested"
            st.rerun()
    else:
        st.markdown("### Riya's view")
        c1, c2, c3 = st.columns(3)
        if c1.button("Approve Cancellation"):
            st.session_state.cancellation_request = "Approved"
            st.session_state.partner_view = False
            st.session_state.screen = "Confirmation"
            st.rerun()
        if c2.button("Reject Cancellation"):
            st.session_state.cancellation_request = "Rejected"
            st.session_state.partner_view = False
            st.session_state.renewal_status = "Active"
            st.success("Cancellation rejected. Subscription remains active.")
        if c3.button("Respond Later"):
            st.session_state.partner_view = False
            st.session_state.cancellation_request = "Requested"
            st.info("Request remains pending.")
        if st.button("Reminder for Riya"):
            st.success("Simulated reminder sent.")


elif nav == "Confirmation":
    st.subheader("Cancellation confirmation")
    if st.session_state.cancellation_request != "Approved":
        st.info("Both members must agree before provider confirmation.")
        if st.button("Back to Renewal"):
            st.session_state.screen = "Renewal"
            st.rerun()
    else:
        st.markdown("**Cancellation approved by both members**")
        st.caption("Provider confirmation pending")
        verified = st.checkbox("I have verified that auto-renewal is disabled on the provider website.")
        if st.button("Confirm Cancellation", type="primary"):
            if not verified:
                st.warning("Please complete the verification checkbox.")
            else:
                st.session_state.renewal_status = "Cancelled"
                st.session_state.cancel_confirmed = True
                st.session_state.provider_verified = True
                st.session_state.history.append("Simulated cancellation confirmed")
                st.success("Cancellation confirmed. Future renewal charge: ₹0.")
                st.markdown(
                    '<div class="sp-card"><div class="sp-title">Confirmation receipt</div>'
                    f'<div>{st.session_state.subscription_name}</div>'
                    '<div>Status: Cancelled</div><div>Future charge: ₹0</div>'
                    '<div>Outstanding repayment is preserved.</div></div>',
                    unsafe_allow_html=True,
                )
        c1, c2 = st.columns(2)
        if c1.button("Back to Dashboard"):
            st.session_state.screen = "Dashboard"
            st.rerun()
        if c2.button("Reset Demo"):
            reset_demo()

st.markdown('<div class="footer">SharedPlan • Made by Team ENTRAVERSE</div>', unsafe_allow_html=True)
