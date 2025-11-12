# Invoice and Receivables Tracking App for Micro-Enterprises: System Design and Implementation Blueprint

## Project Overview & Business Justification

This Streamlit-based application empowers micro-enterprise owners in China and emerging markets to manage delayed payments, assess receivable risks, and forecast cash flow without expensive ERP systems. By providing simple, automated tools for invoice tracking, risk scoring, and reminder generation, the app addresses liquidity pressures from unpaid invoices— a common pain point where delayed receivables can cripple small businesses lacking accounting software.

The solution prioritizes usability for non-technical users: upload Excel/CSV files, view intuitive dashboards, and generate polite email reminders. It runs entirely free using open-source libraries, deployable on Streamlit Community Cloud or locally via Google Colab. Business justification includes reduced bad debt through early risk detection, improved cash flow forecasting, and automated follow-ups to accelerate payments, ultimately enhancing financial stability for micro-enterprises.

## Core Features and Functions

- **Invoice Upload and Parsing**: Upload CSV/Excel files with invoice data; parse and validate fields.
- **Receivables Dashboard**: Display table of invoices with status (paid/unpaid), days outstanding, and aging buckets.
- **Risk Analysis**: Calculate risk scores per invoice/client using financial ratios; flag high-risk items.
- **Data Visualization**: Charts for aging buckets, risk distribution, and client summaries (pie/bar charts).
- **Automated Reminders**: Generate and preview email templates for overdue invoices; send via free SMTP (e.g., Gmail).
- **Cash Flow Forecasting**: Predict upcoming receivables using time-series models (e.g., Prophet or statsmodels).
- **Client Prioritization**: Optional AI-based suggestions using HuggingFace models for prioritizing collection efforts.
- **Export Reports**: Download summarized reports as CSV/PDF.
- **Local Storage**: Save data to local CSV/SQLite for persistence across sessions.

All features focus on simplicity: no complex setups, clear Chinese/English labels, and mobile-friendly Streamlit UI.

## Complete Tech Stack (Free Tools Only)

- **Frontend/UI**: Streamlit (free, community cloud deployment).
- **Data Processing**: Pandas (data manipulation), NumPy (numerical ops).
- **Visualization**: Plotly (interactive charts, free), Matplotlib (static plots).
- **Risk Analysis**: Scikit-Learn (clustering/regression for risk scoring).
- **Forecasting**: Prophet (Facebook's open-source time-series forecasting) or Statsmodels (ARIMA for free forecasting).
- **Email**: smtplib (Python standard library) with SSL for SMTP sending.
- **Storage**: Pandas to/from CSV (local persistence); SQLite (optional lightweight DB).
- **AI (Optional)**: HuggingFace Transformers (free local models for text classification/prioritization).
- **Deployment**: Streamlit Community Cloud (free tier).

No paid APIs, SaaS, or proprietary models; all libraries are open-source and installable via pip.

## Data Schema (for Uploaded Excel/CSV Files)

Invoices are uploaded as CSV/Excel with the following required columns (case-insensitive):

- `Invoice_No` (string): Unique invoice identifier (e.g., "INV-1001").
- `Client` (string): Client name (e.g., "ABC Ltd").
- `Amount` (float): Invoice amount in local currency (e.g., 8000).
- `Due_Date` (date, YYYY-MM-DD): Due date (e.g., "2025-09-30").
- `Paid_Date` (date, optional): Payment date if paid; blank if unpaid.

Derived fields (computed by app):
- `Status` (string): "Paid" or "Unpaid" (based on Paid_Date presence).
- `Days_Outstanding` (int): For unpaid: (Today - Due_Date).days; for paid: (Paid_Date - Due_Date).days.
- `Aging_Bucket` (string): "0-30 days", "31-60 days", "61-90 days", ">90 days" (based on Days_Outstanding).
- `Risk_Score` (float): Calculated formula (see below).
- `Client_Delay_Freq` (float): Ratio of delayed invoices per client (computed from dataset).

Data is stored locally as a Pandas DataFrame; optional SQLite for multi-session persistence.

## Algorithmic Flow and Flow Diagram (Textual Description)

1. **Upload Phase**: User uploads file → Validate schema → Parse to DataFrame → Compute derived fields (Status, Days_Outstanding, Aging_Bucket).
2. **Risk Calculation**: For each unpaid invoice, compute Risk_Score using formula → Aggregate per client (avg score, delay frequency).
3. **Visualization**: Generate charts (aging pie chart, risk bar chart) → Display dashboard.
4. **Reminders**: Filter high-risk/unpaid → Generate email templates → Preview/send via SMTP.
5. **Forecasting**: Aggregate unpaid amounts by projected payment dates → Fit Prophet model → Predict next 60 days cash inflow.
6. **AI Prioritization (Optional)**: Use HuggingFace model to classify clients as "High Priority" based on text features (e.g., client name + amount).
7. **Export**: Save filtered data/reports to CSV.

Flow Diagram (Mermaid-style textual):

```
graph TD
    A[Upload Invoice File] --> B[Parse & Validate Data]
    B --> C[Compute Days Outstanding & Aging]
    C --> D[Calculate Risk Scores]
    D --> E[Generate Visualizations]
    E --> F[Display Dashboard]
    F --> G{User Action}
    G -->|View Reminders| H[Generate Email Templates]
    G -->|Forecast| I[Run Prophet Model]
    G -->|AI Suggest| J[HuggingFace Classification]
    H --> K[Send Emails]
    I --> L[Show Forecast Chart]
    J --> M[Prioritize Clients]
```

## Key Python Libraries (with Justification)

- **Streamlit**: Core UI framework; free, easy web app creation for non-technical users.
- **Pandas**: Data manipulation and analysis; essential for handling CSV/Excel uploads and computations.
- **NumPy**: Numerical operations; supports date calculations and array processing.
- **Plotly**: Interactive visualizations; free, user-friendly charts for aging and risk.
- **Scikit-Learn**: Machine learning for risk scoring (e.g., regression); open-source, no cost.
- **Prophet**: Time-series forecasting; Facebook's free library for predicting receivables trends.
- **Statsmodels** (alternative to Prophet): Free statistical models for ARIMA forecasting if Prophet unavailable.
- **smtplib/ssl**: Standard library for email sending; no external deps, uses free SMTP servers.
- **Transformers (HuggingFace)**: Optional AI; free local models for text-based prioritization.

All installable via `pip install` in requirements.txt; justified by being lightweight, free, and sufficient for micro-enterprise scale.

## Example UI Flow (Streamlit Screens)

1. **Home/Dashboard**: Sidebar menu; main area shows uploaded data table with filters (paid/unpaid, client).
2. **Upload Screen**: File uploader widget → Success message → Redirect to dashboard.
3. **Aging Visualization**: Pie chart for aging buckets; bar chart for risk scores.
4. **Reminders Screen**: List of overdue invoices → Generate email button → Preview modal with template.
5. **Forecast Screen**: Input forecast period → Display line chart of predicted cash inflow.
6. **Settings**: Configure email SMTP (host, port, credentials) → Save locally.

Screens are responsive, with Chinese labels for usability; minimal navigation for simplicity.

## Explanation of Risk Score Formula

Risk Score = (Days_Outstanding / 30) * (1 + Client_Delay_Frequency) * (Amount / 10000)

- **Days_Outstanding / 30**: Normalizes delay to a multiplier (e.g., 60 days = 2x risk).
- **Client_Delay_Frequency**: Ratio of past delayed invoices to total per client (from dataset); adds historical risk.
- **Amount / 10000**: Scales by invoice size (higher amounts increase risk).
- Threshold: >1.5 = "High Risk"; 0.5-1.5 = "Medium"; <0.5 = "Low".

This uses simple financial ratios (e.g., DSO-inspired) for interpretability; computed per invoice, aggregated per client.

## Example Code Snippets for Main Components

### Data Upload and Parsing
```python
import streamlit as st
import pandas as pd

uploaded_file = st.file_uploader("Upload Invoice CSV/Excel", type=['csv', 'xlsx'])
if uploaded_file:
    df = pd.read_csv(uploaded_file) if uploaded_file.name.endswith('.csv') else pd.read_excel(uploaded_file)
    required_cols = ['Invoice_No', 'Client', 'Amount', 'Due_Date', 'Paid_Date']
    if all(col in df.columns for col in required_cols):
        df['Due_Date'] = pd.to_datetime(df['Due_Date'])
        df['Paid_Date'] = pd.to_datetime(df['Paid_Date'], errors='coerce')
        df['Status'] = df['Paid_Date'].notna().map({True: 'Paid', False: 'Unpaid'})
        df['Days_Outstanding'] = (pd.Timestamp.today() - df['Due_Date']).dt.days.where(df['Status'] == 'Unpaid', (df['Paid_Date'] - df['Due_Date']).dt.days)
        st.success("Data loaded successfully!")
        st.dataframe(df)
    else:
        st.error("Missing required columns.")
```

### Risk Scoring
```python
def calculate_risk_score(row, client_delay_freq):
    if row['Status'] == 'Unpaid':
        base = (row['Days_Outstanding'] / 30) * (1 + client_delay_freq.get(row['Client'], 0))
        return base * (row['Amount'] / 10000)
    return 0

client_delays = df.groupby('Client').apply(lambda x: (x['Days_Outstanding'] > 30).sum() / len(x)).to_dict()
df['Risk_Score'] = df.apply(lambda row: calculate_risk_score(row, client_delays), axis=1)
df['Risk_Level'] = pd.cut(df['Risk_Score'], bins=[0, 0.5, 1.5, float('inf')], labels=['Low', 'Medium', 'High'])
```

### Email Reminder Generation
```python
import smtplib
from email.mime.text import MIMEText

def generate_email(invoice):
    subject = f"Friendly Reminder — Invoice #{invoice['Invoice_No']} Pending"
    body = f"Dear {invoice['Client']},\n\nKindly note invoice {invoice['Invoice_No']} of ${invoice['Amount']} was due on {invoice['Due_Date'].date()}. Please let us know if payment has been made.\n\nBest regards,\n[Your Business Name]"
    return subject, body

def send_email(to_email, subject, body, smtp_config):
    msg = MIMEText(body)
    msg['Subject'] = subject
    msg['From'] = smtp_config['from']
    msg['To'] = to_email
    with smtplib.SMTP_SSL(smtp_config['host'], smtp_config['port']) as server:
        server.login(smtp_config['user'], smtp_config['pass'])
        server.sendmail(smtp_config['from'], to_email, msg.as_string())

# In UI: For each high-risk invoice, preview and send
```

### Forecasting with Prophet
```python
from prophet import Prophet

# Aggregate unpaid by due_date
forecast_df = df[df['Status'] == 'Unpaid'].groupby('Due_Date')['Amount'].sum().reset_index()
forecast_df.columns = ['ds', 'y']

model = Prophet()
model.fit(forecast_df)
future = model.make_future_dataframe(periods=60)
forecast = model.predict(future)
st.line_chart(forecast[['ds', 'yhat']].set_index('ds'))
```

## Deployment Instructions (Streamlit Community Cloud)

1. Create GitHub repo with app.py, requirements.txt.
2. In requirements.txt: streamlit, pandas, numpy, plotly, scikit-learn, prophet, transformers (optional).
3. Push code to GitHub.
4. Go to share.streamlit.io, connect GitHub repo, select main branch, set app.py as entry.
5. Deploy; app runs free on community.cloud.streamlit.io.
6. For local/Colab: Run `streamlit run app.py` after pip install.

Note: For email, users input SMTP credentials securely (not stored); advise free Gmail setup.

## Example Output Visualizations

- **Aging Summary Pie Chart**: Slices for 0-30 (40%), 31-60 (30%), 61-90 (20%), >90 (10%) days.
- **Risk Distribution Bar Chart**: Bars for Low/Medium/High risk counts per client.
- **Forecast Line Chart**: X-axis: dates; Y-axis: predicted receivable amounts, showing upward trend.
- **Client Summary Table**: Client name, total outstanding, avg risk score.

Visualizations use Plotly for interactivity; exportable as images.