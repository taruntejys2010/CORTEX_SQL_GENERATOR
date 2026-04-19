CREATE OR REPLACE PROCEDURE NL_TO_SQL(user_question STRING)
RETURNS STRING
LANGUAGE PYTHON
RUNTIME_VERSION = '3.9'
PACKAGES = ('snowflake-snowpark-python')
HANDLER = 'run'
AS $$
def run(session, user_question):
    schema_info = '''
    Table: SALES_ORDERS (order_id, cust_id, product_name,
    category, amount, order_date, status, region)
    Table: PRODUCTS (product_id, product_name, category,
    cost, price, stock, supplier)
    Table: CUSTOMERS (cust_id, cust_name, email, city,
    segment, join_date, tier)
    '''
    prompt = f"""You are a SQL expert. Given this schema:
    {schema_info}
    Convert this to a Snowflake SQL query: {user_question}
    Return ONLY the SQL, nothing else."""

    result = session.sql(f"""
        SELECT SNOWFLAKE.CORTEX.COMPLETE(
            'mistral-7b',
            '{prompt}'
        ) AS sql_query
    """).collect()
    return result[0]['SQL_QUERY']
$$;

-- Test it
CALL NL_TO_SQL('Show top 3 products by total sales');

CREATE OR REPLACE FUNCTION GENERATE_SUMMARY(data_json STRING)
RETURNS STRING
LANGUAGE SQL
AS $$
    SELECT SNOWFLAKE.CORTEX.COMPLETE(
        'mistral-7b',
        'You are a business analyst. Analyze this sales data and
         write a 3-sentence plain English insight summary.
         Focus on trends, top performers, and any concerns: '
         || data_json
    )
$$;

-- Example: summarize Electronics sales
SELECT GENERATE_SUMMARY(
    (SELECT ARRAY_AGG(OBJECT_CONSTRUCT(*))::STRING
     FROM (SELECT category, SUM(amount) total
           FROM SALES_ORDERS GROUP BY 1))
);


