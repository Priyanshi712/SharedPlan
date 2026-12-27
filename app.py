import datetime as dt

import streamlit as st


st.set_page_config(page_title="SharedPlan", page_icon="SP", layout="centered")

CSS = """
<style>
.block-container {max-width: 980px; padding-top: 1.5rem;}
div[data-testid="stMetric"] {background:#fff; border:1px solid #ececf3; border-radius:14px; padding:14px;}
.sp-card {background:#fff; border:1px solid #ececf3; border-radius:14px; padding:18px; margin-bottom:12px;}
.sp-title {font-size:1.15rem; font-weight:700; color:#20202A;}
.sp-muted {color:#71717e; font-size:.9rem;}
.stButton>button {border-radius:10px;}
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

st.title("SharedPlan")
st.caption("Share smarter. Spend fairly.")

screens = ["Dashboard", "Usage & Split", "Payments", "Renewal", "Confirmation"]
nav = st.selectbox("Go to", screens, index=screens.index(st.session_state.screen))
st.session_state.screen = nav


if nav == "Dashboard":
    st.subheader("Welcome, Ananya")
    days_left = max((st.session_state.renewal_date - dt.date.today()).days, 0)
    outstanding = st.session_state.riya_contribution if st.session_state.payment_status != "Paid" else 0
    if st.session_state.renewal_status == "Cancelled":
        charge = "₹0"
    else:
        charge = f"₹{st.session_state.monthly_cost:,.0f}"
    st.markdown(
        f'<div class="sp-card"><div class="sp-title">{st.session_state.subscription_name}</div>'
        f'<div class="sp-muted">Monthly cost: {charge} · Owner: Ananya Sen · Partner: Riya Sharma</div>'
        f'<div class="sp-muted">Renewal: {st.session_state.renewal_date.strftime("%d %b %Y")} · '
        f'Status: {st.session_state.renewal_status}</div></div>',
        unsafe_allow_html=True,
    )
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Monthly cost", charge)
    c2.metric("Your contribution", f"₹{st.session_state.ananya_contribution:,.0f}")
    c3.metric("Pending repayment", f"₹{outstanding:,.0f}")
    c4.metric("Days to renewal", days_left)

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
    st.markdown(
        f'<div class="sp-card"><div class="sp-title">{st.session_state.subscription_name}</div>'
        f'<div>Total: ₹{st.session_state.monthly_cost:,.0f}</div>'
        f'<div>Paid by owner (Ananya): ₹{st.session_state.monthly_cost:,.0f}</div>'
        f'<div>Owed by Riya: ₹{outstanding:,.0f}</div>'
        f'<div>Status: {st.session_state.payment_status}</div></div>',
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
        st.success("Payment marked as received.")
        st.rerun()
    if c3.button("View Payment History"):
        st.session_state.show_history = not st.session_state.get("show_history", False)
    if st.session_state.get("show_history", False):
        st.markdown("**Payment history**")
        for item in reversed(st.session_state.history):
            st.write(f"- {item}")


elif nav == "Renewal":
    st.subheader("Renewal management")
    st.markdown(
        f'<div class="sp-card"><div class="sp-title">{st.session_state.subscription_name}</div>'
        f'<div>Renewal: {st.session_state.renewal_date.strftime("%d %b %Y")}</div>'
        f'<div>Days remaining: {max((st.session_state.renewal_date-dt.date.today()).days,0)}</div>'
        f'<div>Status: {st.session_state.renewal_status}</div></div>',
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
