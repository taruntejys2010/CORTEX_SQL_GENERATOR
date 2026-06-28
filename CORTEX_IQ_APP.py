import streamlit as st
import pandas as pd
from snowflake.snowpark.context import get_active_session

session = get_active_session()

st.title('🧠 CortexIQ — Data Intelligence Platform')
st.markdown('---')

# ── Session State Init ──────────────────────────────────
if 'last_result' not in st.session_state:
    st.session_state['last_result'] = None
if 'last_question' not in st.session_state:
    st.session_state['last_question'] = None
if 'last_sql' not in st.session_state:
    st.session_state['last_sql'] = None

# ── Tab Layout ──────────────────────────────────────────
tab1, tab2, tab3 = st.tabs(['💬 Ask Data', '📊 Dashboard', '🔍 Anomalies'])

# ══════════════════════════════════════════════════════════
# TAB 1 — Natural Language Query
# ══════════════════════════════════════════════════════════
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

                clean_sql = sql_result.strip().strip('`').replace('```sql', '').replace('```', '').strip()

                # Save SQL to session state BEFORE running query
                st.session_state['last_sql']      = clean_sql
                st.session_state['last_question'] = question
                st.session_state['last_result']   = None  # reset until df loads

                df = session.sql(clean_sql).to_pandas()

                # Save result to session state so Tab 2 & 3 can use it
                st.session_state['last_result'] = df

                st.dataframe(df)

                summary_prompt = (
                    "Summarize this data in 2 sentences: " + df.head(10).to_string()
                ).replace("'", "''")
                summary = session.sql(
                    f"SELECT SNOWFLAKE.CORTEX.COMPLETE('mistral-large2', '{summary_prompt}')"
                ).collect()[0][0]
                st.info(f'📝 AI Summary: {summary}')
                st.success('✅ Dashboard and Anomaly tabs updated with this result!')

            except Exception as e:
                st.error(f'Error: {e}')

    # ── SQL Toggle — outside button block so it stays visible ──
    if st.session_state['last_sql']:
        if st.toggle('🔍 Show Generated SQL'):
            st.code(st.session_state['last_sql'], language='sql')

    if st.session_state['last_question']:
        st.caption(f"Last query: *{st.session_state['last_question']}*")

# ══════════════════════════════════════════════════════════
# TAB 2 — Dashboard (context-aware)
# ══════════════════════════════════════════════════════════
with tab2:
    st.subheader('Sales Overview')

    try:
        if st.session_state['last_result'] is not None:
            # ── Filtered mode — based on Tab 1 result ──
            df = st.session_state['last_result']
            st.info(f"📌 Filtered view for: *{st.session_state['last_question']}*")

            if 'AMOUNT' in df.columns:
                col1, col2, col3 = st.columns(3)
                col1.metric('Total Revenue',   f"${df['AMOUNT'].sum():,.0f}")
                col2.metric('Total Orders',    f"{len(df)}")
                col3.metric('Avg Order Value', f"${df['AMOUNT'].mean():,.0f}")

            if 'CATEGORY' in df.columns and 'AMOUNT' in df.columns:
                st.markdown('**Revenue by Category** (from your query)')
                cat_df = df.groupby('CATEGORY')['AMOUNT'].sum().reset_index()
                st.bar_chart(cat_df.set_index('CATEGORY'))

            if 'REGION' in df.columns and 'AMOUNT' in df.columns:
                st.markdown('**Revenue by Region** (from your query)')
                reg_df = df.groupby('REGION')['AMOUNT'].sum().reset_index()
                st.bar_chart(reg_df.set_index('REGION'))

            if 'STATUS' in df.columns:
                st.markdown('**Order Status Breakdown**')
                status_df = df['STATUS'].value_counts().reset_index()
                status_df.columns = ['STATUS', 'COUNT']
                st.dataframe(status_df, use_container_width=True)

            st.markdown('**Full Query Result**')
            st.dataframe(df, use_container_width=True)

            if st.button('🔄 Reset to Full Dashboard'):
                st.session_state['last_result']   = None
                st.session_state['last_question'] = None
                st.session_state['last_sql']      = None
                st.rerun()

        else:
            # ── Default mode — full dataset ──
            st.caption('Showing full dataset. Run a query in Ask Data tab to filter.')

            col1, col2, col3 = st.columns(3)
            totals = session.sql("""
                SELECT SUM(amount), COUNT(*), AVG(amount)
                FROM CORTEX_DB.ANALYTICS.SALES_ORDERS
                WHERE status = 'Completed'
            """).collect()[0]
            col1.metric('Total Revenue',   f'${totals[0]:,.0f}')
            col2.metric('Total Orders',    f'{totals[1]}')
            col3.metric('Avg Order Value', f'${totals[2]:,.0f}')

            st.markdown('**Revenue by Category**')
            cat_df = session.sql("""
                SELECT category, SUM(amount) AS total
                FROM CORTEX_DB.ANALYTICS.SALES_ORDERS
                GROUP BY category
            """).to_pandas()
            st.bar_chart(cat_df.set_index('CATEGORY'))

            st.markdown('**Revenue by Region**')
            reg_df = session.sql("""
                SELECT region, SUM(amount) AS total
                FROM CORTEX_DB.ANALYTICS.SALES_ORDERS
                GROUP BY region
            """).to_pandas()
            st.bar_chart(reg_df.set_index('REGION'))

    except Exception as e:
        st.error(f'Dashboard error: {e}')

# ══════════════════════════════════════════════════════════
# TAB 3 — Anomaly Detection (context-aware)
# ══════════════════════════════════════════════════════════
with tab3:
    st.subheader('Anomaly Detection Results')

    try:
        if st.session_state['last_result'] is not None:
            # ── Filtered mode — Z-score on Tab 1 result ──
            df = st.session_state['last_result'].copy()
            st.info(f"📌 Detecting anomalies within: *{st.session_state['last_question']}*")

            if 'AMOUNT' in df.columns and len(df) > 1:
                mean = df['AMOUNT'].mean()
                std  = df['AMOUNT'].std()

                df['AVG_AMOUNT']  = round(mean, 2)
                df['Z_SCORE']     = ((df['AMOUNT'] - mean) / std).abs().round(2)
                df['STATUS_FLAG'] = df['Z_SCORE'].apply(
                    lambda z: '🔴 ANOMALY' if z > 2 else ('🟡 WATCH' if z > 1 else '🟢 NORMAL')
                )

                col1, col2, col3 = st.columns(3)
                col1.metric('Rows Scanned', len(df))
                col2.metric('Anomalies',    len(df[df['STATUS_FLAG'] == '🔴 ANOMALY']))
                col3.metric('Avg Amount',   f"${mean:,.2f}")

                flagged = df[df['STATUS_FLAG'] == '🔴 ANOMALY']
                if not flagged.empty:
                    st.error(f'⚠️ {len(flagged)} anomalies found in your query result!')
                    st.dataframe(flagged, use_container_width=True)
                else:
                    st.success('✅ No anomalies found in your query result')

                st.markdown('**All Rows with Z-Score**')
                st.dataframe(
                    df.sort_values('Z_SCORE', ascending=False),
                    use_container_width=True
                )

            else:
                st.warning('Need at least 2 rows with an AMOUNT column to detect anomalies.')
                st.dataframe(df, use_container_width=True)

            if st.button('🔄 Reset to Full Anomaly View'):
                st.session_state['last_result']   = None
                st.session_state['last_question'] = None
                st.session_state['last_sql']      = None
                st.rerun()

        else:
            # ── Default mode — full table from SQL view ──
            st.caption('Showing anomalies across full dataset. Run a query in Ask Data tab to filter.')

            anom_df = session.sql(
                'SELECT * FROM CORTEX_DB.ANALYTICS.ANOMALY_DETECTION'
            ).to_pandas()

            col1, col2, col3 = st.columns(3)
            col1.metric('Rows Scanned', len(anom_df))
            col2.metric('Anomalies',    len(anom_df[anom_df['STATUS_FLAG'].astype(str).str.contains('ANOMALY', na=False)]))
            col3.metric('Avg Amount',   f"${anom_df['AVG_ORDER_AMOUNT'].iloc[0]:,.2f}" if 'AVG_ORDER_AMOUNT' in anom_df.columns else 'N/A')

            flagged = anom_df[anom_df['STATUS_FLAG'].astype(str).str.contains('ANOMALY', na=False)]
            if not flagged.empty:
                st.error(f'⚠️ {len(flagged)} anomalies detected in full dataset!')
                st.dataframe(flagged, use_container_width=True)
            else:
                st.success('✅ No anomalies found in full dataset')

            st.markdown('**All Rows with Z-Score**')
            st.dataframe(anom_df, use_container_width=True)

    except Exception as e:
        st.error(f'Anomaly tab error: {e}')
