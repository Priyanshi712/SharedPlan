from streamlit.testing.v1 import AppTest


def run_app():
    at = AppTest.from_file("app.py", default_timeout=10)
    at.run()
    assert not at.exception
    return at


def test_launch_and_dashboard():
    at = run_app()
    assert any("Hey, Ananya!" in item.value for item in at.markdown)
    assert "Welcome, Ananya" in at.subheader[0].value


def test_usage_split_functions():
    at = run_app()
    at.radio[0].set_value("Usage & Split").run()
    text = "\n".join([item.value for item in at.markdown] + [item.value for item in at.text])
    assert "₹125" in text
    assert "₹375" in text


def test_zero_usage_is_safe():
    at = run_app()
    at.radio[0].set_value("Usage & Split").run()
    at.number_input[0].set_value(0).run()
    at.number_input[1].set_value(0).run()
    assert at.warning


def test_navigation():
    at = run_app()
    at.radio[0].set_value("Payments").run()
    assert at.subheader[0].value == "Payment tracker"


def button(at, label):
    return next(item for item in at.button if item.label == label)


def click(at, label):
    button(at, label).click().run()
    assert not at.exception


def test_edit_cancel_and_save():
    at = run_app()
    click(at, "Edit plan")
    at.text_input[0].set_value("Temporary")
    click(at, "Cancel")
    assert at.session_state["subscription_name"] == "Canva Pro"
    click(at, "Edit plan")
    at.text_input[0].set_value("Family plan")
    click(at, "Save subscription")
    assert at.session_state["subscription_name"] == "Family plan"
    assert not at.text_input


def test_split_and_payment_shortcuts():
    at = run_app()
    click(at, "Split Payment")
    assert at.radio[0].value == "Usage & Split"
    at.radio[1].set_value("Equal").run()
    click(at, "Confirm Split")
    assert at.session_state["riya_contribution"] == 250
    click(at, "View Payments")
    assert at.radio[0].value == "Payments"
    click(at, "Send Reminder")
    assert at.info
    click(at, "Mark Payment as Received")
    assert at.success and not at.info
    assert button(at, "Send Reminder").disabled
    assert button(at, "Mark Payment as Received").disabled
    click(at, "View Payment History")
    assert any("repayment" in item.value for item in at.markdown)
    click(at, "Hide Payment History")
    assert not at.session_state["show_history"]


def test_renewal_approval_and_reset():
    at = run_app()
    click(at, "Manage Renewal")
    click(at, "Request Cancellation")
    click(at, "Switch to Riya's view")
    click(at, "Respond Later")
    click(at, "Switch to Riya's view")
    click(at, "Approve Cancellation")
    assert at.radio[0].value == "Confirmation"
    assert button(at, "Confirm Cancellation").disabled
    at.checkbox[0].check().run()
    click(at, "Confirm Cancellation")
    assert at.session_state["renewal_status"] == "Cancelled"
    click(at, "Back to Dashboard")
    assert at.radio[0].value == "Dashboard"
    click(at, "Manage Renewal")
    click(at, "View confirmation")
    assert at.success and not at.checkbox
    click(at, "Reset Demo")
    assert at.radio[0].value == "Dashboard"
    assert at.session_state["renewal_status"] == "Active"
