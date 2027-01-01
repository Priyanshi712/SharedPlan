# SharedPlan

**[Try the live demo on Streamlit ↗](https://shared-plans.streamlit.app/)**

SharedPlan helps two people split a subscription bill, track who owes what, and decide together whether to renew.

## Try the demo

Ananya paid ₹500 for a month of Canva Pro. She used it for 2 days and Riya used it for 6. Open **Usage & Split** to compare what each person pays.

| Split method | Ananya | Riya |
| --- | ---: | ---: |
| Equal | ₹250 | ₹250 |
| Usage-based | ₹125 | ₹375 |

1. Change the usage days, choose a method, and select **Confirm Split**.
2. Open **Payments** to see what Riya owes, try a reminder, or mark her payment as received.
3. Open **Renewal** to request cancellation. Switch to Riya’s view to approve or reject it. After approval, use **Confirmation** to record that auto-renewal is off.

Select **Reset Demo** on the **Dashboard** to start over.

> This prototype keeps changes in your Streamlit session. It simulates payments, reminders, and cancellations. It never moves money, sends messages, or changes a real subscription.

## Run locally

From the repository folder in PowerShell, run the following commands with Python installed.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the localhost URL printed by Streamlit.

## Run tests

```powershell
python -m pip install pytest
python -m pytest test_app.py
```

Built by **Team ENTRAVERSE** with Python, Streamlit, and Plotly.
