import datetime as dt
from html import escape
from pathlib import Path

import plotly.graph_objects as go
import streamlit as st


st.set_page_config(page_title="SharedPlan", page_icon=":material/layers:", layout="centered")
st.html(Path(__file__).with_name("style.css"))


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
        "editing": False,
        "partner_view": False,
        "show_history": False,
    }


def ensure_state():
    for key, value in initial_state().items():
        if key not in st.session_state:
            st.session_state[key] = value


def reset_demo():
    for key, value in initial_state().items():
        st.session_state[key] = value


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


def rupees(amount):
    return f"₹{amount:,.2f}".removesuffix(".00")


def close_editor():
    st.session_state.editing = False


def navigate(screen):
    st.session_state.screen = screen
    close_editor()


def approve_cancellation():
    st.session_state.cancellation_request = "Approved"
    st.session_state.partner_view = False
    navigate("Confirmation")


def action(label, icon, *, primary=False, **kwargs):
    return st.button(
        label, icon=f":material/{icon}:", width="stretch",
        type="primary" if primary else "secondary", wrap=True, **kwargs,
    )


def usage_chart(ananya, riya):
    total = ananya + riya
    if not total:
        st.caption("No usage recorded yet. The bill is split equally.")
        return
    chart, legend = st.columns([1, 1.1], vertical_alignment="center", wrap=False)
    with chart:
        fig = go.Figure(go.Pie(
            labels=["Ananya", "Riya"], values=[ananya, riya], hole=.74,
            marker=dict(colors=["#6145DC", "#22B8A5"], line=dict(color="white", width=3)),
            sort=False, direction="clockwise", textinfo="none",
            hovertemplate="%{label} · %{percent}<extra></extra>",
        ))
        fig.update_layout(
            height=148, margin=dict(l=0, r=0, t=0, b=0), showlegend=False,
            paper_bgcolor="rgba(0,0,0,0)",
            annotations=[dict(text=f"<b>{total}</b><br>{'day' if total == 1 else 'days'}", showarrow=False,
                              font=dict(size=16, color="#252441"))],
        )
        st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})
    with legend:
        for member, days, color in [("Ananya", ananya, "purple"), ("Riya", riya, "teal")]:
            st.markdown(
                f'<div class="member {color}"><b>{member}</b>'
                f'<div>{days} {"day" if days == 1 else "days"} · {days / total:.0%}</div></div>',
                unsafe_allow_html=True,
            )


def edit_subscription():
    with st.container(border=True, key="editor"):
        st.markdown("**Edit subscription**")
        name = st.text_input("Subscription name", state.subscription_name)
        amount_col, date_col = st.columns(2)
        amount = amount_col.number_input("Monthly amount (₹)", min_value=1, value=int(state.monthly_cost))
        renewal = date_col.date_input("Renewal date", state.renewal_date)
        save, cancel = st.columns(2)
        with save:
            if action("Save subscription", "check", primary=True):
                state.subscription_name = name.strip() or "Subscription"
                state.monthly_cost = int(amount)
                state.renewal_date = renewal
                state.editing = False
                st.toast("Subscription saved", icon=":material/check_circle:")
                st.rerun()
        with cancel:
            if action("Cancel", "close"):
                state.editing = False
                st.rerun()


ensure_state()
state = st.session_state
st.markdown(
    '<div class="masthead"><div class="brand"><span class="mark"></span>SharedPlan</div>'
    '<div class="profile"><span class="demo">Demo</span>Ananya Sen'
    '<span class="avatar" title="Hey, Ananya!">AS</span></div></div>',
    unsafe_allow_html=True,
)

screens = ["Dashboard", "Usage & Split", "Payments", "Renewal", "Confirmation"]
nav = st.radio(
    "Navigation", screens, key="screen", horizontal=True, label_visibility="collapsed",
    on_change=close_editor,
)
name = escape(state.subscription_name)
cost = state.monthly_cost
paid = state.payment_status == "Paid"
outstanding = 0 if paid else state.riya_contribution
cancelled = state.renewal_status == "Cancelled"
renewal_date = state.renewal_date.strftime("%d %b %Y")
days_left = (state.renewal_date - dt.date.today()).days
countdown = "Past due" if days_left < 0 else "Today"
if days_left > 0:
    countdown = f"{days_left} {'day' if days_left == 1 else 'days'}"

if nav == "Dashboard":
    title, edit = st.columns([4, 1], vertical_alignment="center", wrap=False)
    title.subheader("Welcome, Ananya", anchor=False)
    with edit:
        if action("Edit plan", "tune", key="manage"):
            state.editing = not state.editing
    if state.editing:
        edit_subscription()

    charge = 0 if cancelled else cost
    status = "cancelled" if cancelled else "active"
    st.markdown(
        f'<div class="plan"><div class="plan-top">'
        f'<div class="plan-icon">{escape(state.subscription_name[:1].upper())}</div>'
        f'<div class="plan-details"><div class="plan-title">{name}'
        f'<span class="badge {status}">{state.renewal_status}</span></div>'
        f'<div class="plan-members">Ananya Sen &amp; Riya Sharma</div></div>'
        f'<div class="price">{rupees(charge)}<small> / month</small></div></div>'
        f'<div class="stats"><div>Your share<strong>{rupees(state.ananya_contribution)}</strong></div>'
        f'<div>Riya owes<strong>{rupees(outstanding)}</strong></div>'
        f'<div>{"Renewal" if cancelled else "Renews " + state.renewal_date.strftime("%d %b")}'
        f'<strong>{"Off" if cancelled else countdown}</strong></div></div></div>',
        unsafe_allow_html=True,
    )

    if round(state.ananya_contribution + state.riya_contribution, 2) != cost:
        st.info("The monthly amount changed. Use Split Payment to update the shares shown above.")
    with st.container(key="shortcuts"):
        split, payments, renewal = st.columns(3, gap="small")
        with split:
            action("Split Payment", "call_split", primary=True, on_click=navigate, args=("Usage & Split",))
        with payments:
            action("View Payments", "account_balance_wallet", on_click=navigate, args=("Payments",))
        with renewal:
            action("Manage Renewal", "event_repeat", on_click=navigate, args=("Renewal",))

    usage, comparison = st.columns(2, border=True)
    with usage:
        st.markdown("**Usage breakdown**")
        usage_chart(state.usage_ananya, state.usage_riya)
    with comparison:
        equal = cost / 2
        by_usage, _ = split_amounts(cost, state.usage_ananya, state.usage_riya, "Usage-Based")
        diff = equal - by_usage
        comparison_text = "Both options cost you the same."
        if diff:
            better = "usage-based" if diff > 0 else "equal"
            comparison_text = f"You save <b>{rupees(abs(diff))}</b> with the {better} split."
        st.markdown("**Your share by split method**")
        st.markdown(
            f'<div class="comparison"><div>Equal <b>{rupees(equal)}</b></div>'
            f'<div>Usage-based <b>{rupees(by_usage)}</b></div></div>'
            f'<div class="insight">{comparison_text}</div>', unsafe_allow_html=True,
        )
    st.button("Reset Demo", icon=":material/restart_alt:", on_click=reset_demo, type="tertiary")

elif nav == "Usage & Split":
    st.subheader("Usage & bill splitting", anchor=False)
    st.caption(f"Compare two ways to split {rupees(cost)}.")
    with st.container(border=True, key="split_options"):
        a_col, r_col = st.columns(2, wrap=False)
        a_usage = a_col.number_input("Ananya usage (days)", min_value=0, value=int(state.usage_ananya))
        r_usage = r_col.number_input("Riya usage (days)", min_value=0, value=int(state.usage_riya))
        if not (a_usage + r_usage):
            st.warning("Both usage values are zero. Equal splitting will be used.")
        equal_a, equal_r = split_amounts(cost, a_usage, r_usage, "Equal")
        usage_a, usage_r = split_amounts(cost, a_usage, r_usage, "Usage-Based")
        method = st.radio("Select split", ["Equal", "Usage-Based"], horizontal=True,
                          index=0 if state.split_method == "Equal" else 1, key="method")
        equal_col, usage_col = st.columns(2, wrap=False)
        for column, a_share, r_share in [(equal_col, equal_a, equal_r), (usage_col, usage_a, usage_r)]:
            column.markdown(
                f'<div class="split-values"><div>Ananya <b>{rupees(a_share)}</b></div>'
                f'<div>Riya <b>{rupees(r_share)}</b></div></div>',
                unsafe_allow_html=True,
            )
        if action("Confirm Split", "check_circle", primary=True):
            a, r = split_amounts(cost, a_usage, r_usage, method)
            state.usage_ananya = int(a_usage)
            state.usage_riya = int(r_usage)
            state.split_method = method
            state.confirmed_method = method if a_usage + r_usage else "Equal"
            state.ananya_contribution = a
            state.riya_contribution = r
            st.success(f"Confirmed {state.confirmed_method} split. Ananya pays {rupees(a)} and Riya pays {rupees(r)}.")
            action("View Payments", "account_balance_wallet", on_click=navigate, args=("Payments",))
    if a_usage + r_usage:
        with st.container(border=True, key="usage_details"):
            st.markdown("**Usage breakdown**")
            usage_chart(a_usage, r_usage)
            if equal_a > usage_a:
                st.caption(f"Ananya saves {rupees(equal_a - usage_a)} with a usage-based split.")


elif nav == "Payments":
    st.subheader("Payment tracker", anchor=False)
    st.markdown(
        f'<div class="panel"><div class="panel-title">{name}'
        f'<span class="badge {"active" if paid else "pending"}">{state.payment_status}</span></div>'
        f'<div class="comparison"><div>Paid by Ananya <b>{rupees(cost)}</b></div>'
        f'<div>Riya owes <b>{rupees(outstanding)}</b></div></div></div>',
        unsafe_allow_html=True,
    )
    if paid:
        st.success("Payment received. Riya’s balance is clear.")
    elif state.reminder:
        st.info(state.reminder)
    receive, remind, history = st.columns([1.3, 1, 1.15])
    with receive:
        if action("Mark Payment as Received", "check_circle", primary=True, disabled=paid):
            state.payment_status = "Paid"
            state.history.append("Simulated repayment marked received from Riya")
            st.rerun()
    with remind:
        if action("Send Reminder", "notifications", disabled=paid):
            state.reminder = "Simulated reminder sent to Riya Sharma."
            st.rerun()
    with history:
        if action("Hide Payment History" if state.show_history else "View Payment History", "history"):
            state.show_history = not state.show_history
            st.rerun()
    if state.show_history:
        with st.container(border=True, key="history"):
            st.markdown("**Payment history**")
            for item in reversed(state.history):
                st.write("•", item)


elif nav == "Renewal":
    st.subheader("Renewal management", anchor=False)
    st.markdown(
        f'<div class="panel"><div class="panel-title">{name}'
        f'<span class="badge {"cancelled" if cancelled else "active"}">{state.renewal_status}</span></div>'
        f'<div class="comparison"><div>Next renewal <b>{"Off" if cancelled else renewal_date + " · " + countdown}</b></div>'
        f'<div>Next charge <b>{rupees(0 if cancelled else cost)}</b></div></div></div>',
        unsafe_allow_html=True,
    )
    if cancelled or state.cancellation_request == "Approved":
        action("View confirmation" if cancelled else "Finish cancellation", "receipt_long",
               primary=True, on_click=navigate, args=("Confirmation",))
    elif state.partner_view:
        st.markdown("**Riya’s view** · Ananya requested cancellation.")
        approve, reject, later = st.columns(3)
        with approve:
            action("Approve Cancellation", "check", primary=True, on_click=approve_cancellation)
        with reject:
            if action("Reject Cancellation", "close"):
                state.cancellation_request = "Rejected"
                state.partner_view = False
                state.renewal_status = "Active"
                st.rerun()
        with later:
            if action("Respond Later", "schedule"):
                state.partner_view = False
                st.rerun()
    else:
        pending = state.cancellation_request == "Requested"
        if pending:
            st.info("Waiting for Riya to respond to the cancellation request.")
            if action("Switch to Riya's view", "switch_account", primary=True):
                state.partner_view = True
                st.rerun()
        elif state.cancellation_request == "Rejected":
            st.info("Riya declined the request. The subscription remains active.")
        keep, request = st.columns(2)
        with keep:
            if action("Continue Subscription", "event_available", primary=not pending):
                state.cancellation_request = "None"
                state.renewal_status = "Active"
                st.toast("Subscription will continue.", icon=":material/check_circle:")
                st.rerun()
        with request:
            if pending:
                if action("Reminder for Riya", "notifications"):
                    st.success("Simulated reminder sent.")
            elif action("Request Cancellation", "event_busy", key="request_cancel"):
                state.cancellation_request = "Requested"
                st.rerun()


elif nav == "Confirmation":
    st.subheader("Cancellation confirmation", anchor=False)
    if state.cancellation_request != "Approved":
        st.info("Both members must agree before provider confirmation.")
        action("Back to Renewal", "arrow_back", primary=True, on_click=navigate, args=("Renewal",))
    else:
        if not cancelled:
            with st.container(border=True, key="verification"):
                st.markdown("**Both members approved cancellation.**")
                st.caption("Turn off auto-renewal on the provider’s website before confirming here.")
                verified = st.checkbox("I have verified that auto-renewal is disabled on the provider website.")
                if action("Confirm Cancellation", "event_busy", primary=True, disabled=not verified):
                    state.renewal_status = "Cancelled"
                    state.cancel_confirmed = True
                    state.provider_verified = True
                    state.history.append("Simulated cancellation confirmed")
                    st.rerun()
        else:
            st.success("Cancellation confirmed. Future renewal charge: ₹0.")
            with st.container(border=True, key="receipt"):
                st.markdown("**Confirmation receipt**")
                st.text(f"{state.subscription_name} · Cancelled")
                st.write(f"Outstanding repayment: {rupees(outstanding)}")
        back, reset = st.columns(2)
        with back:
            action("Back to Dashboard", "arrow_back", on_click=navigate, args=("Dashboard",))
        with reset:
            action("Reset Demo", "restart_alt", on_click=reset_demo)

st.markdown('<div class="footer">SharedPlan · Made by Team ENTRAVERSE</div>', unsafe_allow_html=True)
