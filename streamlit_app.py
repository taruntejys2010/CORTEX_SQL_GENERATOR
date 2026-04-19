import streamlit as st
import pandas as pd
from snowflake.snowpark.context import get_active_session

session = get_active_session()

st.title('🧠 Cortex — Data Intelligence Platform')
st.markdown('---')

tab1, tab2, tab3 = st.tabs(['💬 Ask Data', '📊 Dashboard', '🔍 Anomalies'])

with tab1:
    st.subheader('Ask a question in plain English')
    question = st.text_input('Your question:', 'What are the top 5 products by sales?')
    if st.button('Generate SQL & Run'):
        with st.spinner('Cortex is thinking...'):
            try:
                prompt = (
                    "You are a SQL expert. Given this table: "
                    "CORTEX_DB.ANALYTICS.SALES_ORDERS(order_id STRING, cust_id STRING, product_name STRING, "
                    "category STRING, amount NUMBER, order_date DATE, status STRING, region STRING). "
                    "Generate ONLY a valid Snowflake SQL query for: " + question +
                    ". Return ONLY the raw SQL, no markdown, no backticks, no explanation."
                )
                safe_prompt = prompt.replace("'", "''")
                sql_result = session.sql(
                    f"SELECT SNOWFLAKE.CORTEX.COMPLETE('mistral-large2', '{safe_prompt}')"
                ).collect()[0][0]
                clean_sql = sql_result.strip().strip('`').replace('```sql','').replace('```','').strip()
                st.code(clean_sql, language='sql')
                df = session.sql(clean_sql).to_pandas()
                st.dataframe(df)
                summary_prompt = ("Summarize this data in 2 sentences: " + df.head(10).to_string()).replace("'", "''")
                summary = session.sql(
                    f"SELECT SNOWFLAKE.CORTEX.COMPLETE('mistral-large2', '{summary_prompt}')"
                ).collect()[0][0]
                st.info(f'📝 AI Summary: {summary}')
            except Exception as e:
                st.error(f'Error: {e}')

with tab2:
    st.subheader('Sales Overview')
    try:
        col1, col2, col3 = st.columns(3)
        totals = session.sql("""
            SELECT SUM(amount), COUNT(*), AVG(amount)
            FROM CORTEX_DB.ANALYTICS.SALES_ORDERS WHERE status='Completed'
        """).collect()[0]
        col1.metric('Total Revenue', f'${totals[0]:,.0f}')
        col2.metric('Total Orders', f'{totals[1]}')
        col3.metric('Avg Order Value', f'${totals[2]:,.0f}')
        cat_df = session.sql("""
            SELECT category, SUM(amount) AS total
            FROM CORTEX_DB.ANALYTICS.SALES_ORDERS GROUP BY category
        """).to_pandas()
        st.bar_chart(cat_df.set_index('CATEGORY'))
    except Exception as e:
        st.error(f'Dashboard error: {e}')

with tab3:
    st.subheader('Anomaly Detection Results')
    try:
        anom_df = session.sql('SELECT * FROM CORTEX_DB.ANALYTICS.ANOMALY_DETECTION').to_pandas()
        flagged = anom_df[anom_df['STATUS_FLAG'].astype(str).str.contains('ANOMALY', na=False)]
        if not flagged.empty:
            st.error(f'⚠️ {len(flagged)} anomalies detected!')
            st.dataframe(flagged)
        else:
            st.success('✅ No anomalies found')
        st.dataframe(anom_df)
    except Exception as e:
        st.error(f'Anomaly tab error: {e}')