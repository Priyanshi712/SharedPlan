from streamlit.testing.v1 import AppTest


def run_app():
    at = AppTest.from_file("app.py", default_timeout=10)
    at.run()
    assert not at.exception
    return at


def test_launch_and_dashboard():
    at = run_app()
    assert at.title[0].value == "SharedPlan"
    assert "Welcome, Ananya" in at.subheader[0].value


def test_usage_split_functions():
    at = run_app()
    at.selectbox[0].select("Usage & Split").run()
    text = "\n".join(item.value for item in at.markdown)
    assert "₹125" in text
    assert "₹375" in text


def test_zero_usage_is_safe():
    at = run_app()
    at.selectbox[0].select("Usage & Split").run()
    at.number_input[0].set_value(0).run()
    at.number_input[1].set_value(0).run()
    assert at.warning


def test_navigation():
    at = run_app()
    at.selectbox[0].select("Payments").run()
    assert at.subheader[0].value == "Payment tracker"
