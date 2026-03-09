
import streamlit as st
import requests
from datetime import datetime
import pandas as pd
import plotly.express as px

# Set your country code (e.g., 'US', 'PH', 'GB')
COUNTRY_CODE = 'PH'

API_URL = f"https://date.nager.at/api/v3/PublicHolidays/{datetime.now().year}/{COUNTRY_CODE}"



def fetch_public_holidays(year):
    if year == 'All':
        all_holidays = []
        for y in range(2020, 2026):
            url = f"https://date.nager.at/api/v3/PublicHolidays/{y}/{COUNTRY_CODE}"
            try:
                response = requests.get(url)
                response.raise_for_status()
                holidays = response.json()
                for h in holidays:
                    h['year'] = y
                all_holidays.extend(holidays)
            except Exception as e:
                st.error(f"Failed to fetch public holidays for {y}: {e}")
        return all_holidays
    else:
        url = f"https://date.nager.at/api/v3/PublicHolidays/{year}/{COUNTRY_CODE}"
        try:
            response = requests.get(url)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            st.error(f"Failed to fetch public holidays for {year}: {e}")
            return []



def render(selected_year=None):
    st.header("📅 Public Holidays")

    holidays = fetch_public_holidays(selected_year)
    if not holidays:
        st.info(f"No holiday data available for {selected_year}.")
        return

    # Convert to DataFrame for analysis
    df = pd.DataFrame(holidays)
    df['date'] = pd.to_datetime(df['date'])
    df['month'] = df['date'].dt.strftime('%B')
    if selected_year == datetime.now().year:
        today = datetime.now().date()
        upcoming = df[df['date'].dt.date >= today]
    else:
        upcoming = df

    with st.container(border=True):
        st.markdown("### 📋 Executive Summary")
        st.markdown("""
        This section provides an overview of official public holidays in the Philippines from 2020 to 2025. Understanding the distribution and timing of public holidays helps HR and business leaders plan workforce schedules, anticipate potential impacts on productivity, and support employee well-being. The summary metrics and visualizations below offer quick insights into the frequency and timing of holidays throughout the year.
        """)

    with st.container(border=True):
        st.markdown("### 📊 Summary Metrics")
        col1, col2, col3 = st.columns(3)
        col1.metric('Total Holidays', len(df))
        col2.metric('Upcoming Holidays', len(upcoming))
        col3.metric('Months with Most Holidays', df['month'].value_counts().idxmax())
    # Allow year selection if not provided
    if selected_year is None:
        selected_year = datetime.now().year

    holidays = fetch_public_holidays(selected_year)
    if not holidays:
        st.info(f"No holiday data available for {selected_year}.")
        return

    # Convert to DataFrame for analysis
    df = pd.DataFrame(holidays)
    df['date'] = pd.to_datetime(df['date'])
    df['month'] = df['date'].dt.strftime('%B')
    if selected_year == datetime.now().year:
        today = datetime.now().date()
        upcoming = df[df['date'].dt.date >= today]
    else:
        upcoming = df


    # Bar chart: Holidays per month (calendar order)
    with st.container(border=True):
        st.markdown('### Holidays per Month')
        # Define calendar order for months
        calendar_months = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
        month_counts = df['month'].value_counts().reindex(calendar_months, fill_value=0)
        fig = px.bar(
            x=month_counts.index,
            y=month_counts.values,
            labels={'x': 'Month', 'y': 'Number of Holidays'},
            title='',
            text=month_counts.values
        )
        fig.update_traces(marker_color='#6495ED', textposition='outside')
        fig.update_layout(yaxis=dict(tickformat='d'), xaxis_title='Month', yaxis_title='Number of Holidays', title_text='')
        st.plotly_chart(fig, use_container_width=True)

    # List holidays (upcoming if current year, all if past/future)
    # No holiday list for 'All' or specific years; only show summary, metrics, and charts
