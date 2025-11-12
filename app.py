import streamlit as st
import pandas as pd
import numpy as np
try:
    import plotly.express as px
except Exception:
    px = None
from prophet import Prophet
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import smtplib
from email.mime.text import MIMEText

st.title("Invoice and Receivables Tracker for Micro-Enterprises")

# Sidebar for settings
st.sidebar.header("Settings")
smtp_host = st.sidebar.text_input("SMTP Host", "smtp.gmail.com")
smtp_port = st.sidebar.number_input("SMTP Port", 465)
smtp_user = st.sidebar.text_input("SMTP User")
smtp_pass = st.sidebar.text_input("SMTP Password", type="password")

smtp_config = {
    'host': smtp_host,
    'port': smtp_port,
    'user': smtp_user,
    'pass': smtp_pass
}

# Upload file
uploaded_file = st.file_uploader("Upload Invoice CSV/Excel", type=['csv', 'xlsx'])
if uploaded_file:
    df = pd.read_csv(uploaded_file) if uploaded_file.name.endswith('.csv') else pd.read_excel(uploaded_file)
    required_cols = ['Invoice_No', 'Client', 'Amount', 'Due_Date']
    if all(col in df.columns for col in required_cols):
        df['Due_Date'] = pd.to_datetime(df['Due_Date'], errors='coerce')
        df['Paid_Date'] = pd.to_datetime(df.get('Paid_Date'), errors='coerce')
        if df['Due_Date'].isna().any():
            st.warning("Some Due_Date values are invalid and have been set to NaT. Please check your data.")
        df['Status'] = df['Paid_Date'].notna().map({True: 'Paid', False: 'Unpaid'})
        today = pd.Timestamp.today()
        def calculate_days(row):
            if row['Status'] == 'Unpaid':
                if pd.notna(row['Due_Date']):
                    return (today - row['Due_Date']).days
                else:
                    return 0
            else:
                if pd.notna(row['Due_Date']) and pd.notna(row['Paid_Date']):
                    return (row['Paid_Date'] - row['Due_Date']).days
                else:
                    return 0

        df['Days_Outstanding'] = df.apply(calculate_days, axis=1)
        df['Aging_Bucket'] = pd.cut(df['Days_Outstanding'], bins=[-np.inf, 0, 30, 60, 90, np.inf],
                                    labels=['Paid', '0-30 days', '31-60 days', '61-90 days', '>90 days'])

        # Compute client delay frequency
        client_delays = df.groupby('Client').apply(lambda x: (x['Days_Outstanding'] > 30).mean()).to_dict()

        def calculate_risk_score(row):
            if row['Status'] == 'Unpaid':
                base = (row['Days_Outstanding'] / 30) * (1 + client_delays.get(row['Client'], 0))
                return base * (row['Amount'] / 10000)
            return 0

        df['Risk_Score'] = df.apply(calculate_risk_score, axis=1)
        df['Risk_Level'] = pd.cut(df['Risk_Score'], bins=[0, 0.5, 1.5, np.inf], labels=['Low', 'Medium', 'High'])

        st.session_state['df'] = df
        st.success("Data loaded and processed!")
    else:
        st.error("Missing required columns: Invoice_No, Client, Amount, Due_Date")

# If data loaded
if 'df' in st.session_state:
    df = st.session_state['df']

    tab1, tab2, tab3, tab4, tab5 = st.tabs(["Dashboard", "Visualizations", "Reminders", "Forecast", "AI Prioritization"])

    with tab1:
        st.header("Dashboard")
        st.dataframe(df)

    with tab2:
        st.header("Visualizations")
        aging_counts = df[df['Status'] == 'Unpaid']['Aging_Bucket'].value_counts()
        if px is not None:
            fig1 = px.pie(aging_counts, names=aging_counts.index, title="Aging Buckets for Unpaid Invoices")
            st.plotly_chart(fig1)
        else:
            st.info("Install plotly to view aging bucket charts: pip install plotly")

        risk_counts = df['Risk_Level'].value_counts()
        if px is not None:
            fig2 = px.bar(risk_counts, title="Risk Levels Distribution")
            st.plotly_chart(fig2)
        else:
            st.info("Install plotly to view risk level distribution: pip install plotly")

    with tab3:
        st.header("Email Reminders")
        high_risk = df[(df['Risk_Level'] == 'High') & (df['Status'] == 'Unpaid')]
        if not high_risk.empty:
            for _, row in high_risk.iterrows():
                subject = f"Friendly Reminder — Invoice #{row['Invoice_No']} Pending"
                body = f"Dear {row['Client']},\n\nKindly note invoice {row['Invoice_No']} of ${row['Amount']} was due on {row['Due_Date'].date()}. Please let us know if payment has been made.\n\nBest regards,\n[Your Business Name]"
                st.write(f"**Invoice: {row['Invoice_No']} - Client: {row['Client']}**")
                st.text(f"Subject: {subject}")
                st.text_area("Body", body, height=100, key=f"body_{row['Invoice_No']}")
                if 'Client_Email' in df.columns and pd.notna(row.get('Client_Email')):
                    if st.button(f"Send Email to {row['Client']}", key=f"send_{row['Invoice_No']}"):
                        try:
                            msg = MIMEText(body)
                            msg['Subject'] = subject
                            msg['From'] = smtp_config['user']
                            msg['To'] = row['Client_Email']
                            with smtplib.SMTP_SSL(smtp_config['host'], smtp_config['port']) as server:
                                server.login(smtp_config['user'], smtp_config['pass'])
                                server.sendmail(smtp_config['user'], row['Client_Email'], msg.as_string())
                            st.success("Email sent!")
                        except Exception as e:
                            st.error(f"Failed to send: {e}")
                else:
                    st.info("Add 'Client_Email' column to data for auto-send.")
        else:
            st.info("No high-risk invoices to remind.")

    with tab4:
        st.header("Cash Flow Forecast")
        forecast_df = df[df['Status'] == 'Unpaid'].groupby('Due_Date')['Amount'].sum().reset_index()
        forecast_df.columns = ['ds', 'y']
        if not forecast_df.empty:
            model = Prophet()
            model.fit(forecast_df)
            future = model.make_future_dataframe(periods=60)
            forecast = model.predict(future)
            if px is not None:
                fig = px.line(forecast, x='ds', y='yhat', title="60-Day Receivables Forecast")
                st.plotly_chart(fig)
            else:
                st.info("plotly not installed; showing simplified forecast chart. Install plotly for full visuals: pip install plotly")
                st.line_chart(forecast.set_index('ds')['yhat'])
        else:
            st.info("No unpaid invoices for forecasting.")

    with tab5:
        st.header("AI-Based Client Prioritization")
        features = df[['Amount', 'Days_Outstanding']].fillna(0)
        if not features.empty:
            scaler = StandardScaler()
            scaled = scaler.fit_transform(features)
            kmeans = KMeans(n_clusters=3, random_state=42)
            df['Priority_Cluster'] = kmeans.fit_predict(scaled)
            cluster_labels = {0: 'Low Priority', 1: 'Medium Priority', 2: 'High Priority'}
            df['Priority'] = df['Priority_Cluster'].map(cluster_labels)
            st.dataframe(df[['Client', 'Priority']])
            st.info("Clusters based on Amount and Days Outstanding using K-Means.")
        else:
            st.info("No data for prioritization.")

else:
    st.info("Upload invoice data to get started.")