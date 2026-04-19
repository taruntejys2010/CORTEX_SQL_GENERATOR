-- Create database and schema
CREATE DATABASE IF NOT EXISTS CORTEX_DB;
USE DATABASE CORTEX_DB;
CREATE SCHEMA IF NOT EXISTS ANALYTICS;
USE SCHEMA ANALYTICS;

-- Create warehouse (XS is enough)
CREATE WAREHOUSE IF NOT EXISTS CORTEX_WH
  WAREHOUSE_SIZE = 'X-SMALL'
  AUTO_SUSPEND = 60
  AUTO_RESUME = TRUE;
USE WAREHOUSE CORTEX_WH;

-- Sales orders table
CREATE TABLE IF NOT EXISTS SALES_ORDERS (
  order_id     STRING,
  cust_id      STRING,
  product_name STRING,
  category     STRING,
  amount       NUMBER(10,2),
  order_date   DATE,
  status       STRING,
  region       STRING
);

-- Products table
CREATE TABLE IF NOT EXISTS PRODUCTS (
  product_id   STRING,
  product_name STRING,
  category     STRING,
  cost         NUMBER(10,2),
  price        NUMBER(10,2),
  stock        INT,
  supplier     STRING
);

-- Customers table
CREATE TABLE IF NOT EXISTS CUSTOMERS (
  cust_id      STRING,
  cust_name    STRING,
  email        STRING,
  city         STRING,
  segment      STRING,
  join_date    DATE,
  tier         STRING
);

-- Insert sample sales orders
INSERT INTO SALES_ORDERS VALUES
  ('ORD-001','C101','Laptop Pro','Electronics',1299.00,'2024-01-05','Completed','North'),
  ('ORD-002','C102','Office Chair','Furniture',349.00,'2024-01-07','Completed','South'),
  ('ORD-003','C103','Wireless Mouse','Electronics',49.00,'2024-01-10','Returned','East'),
  ('ORD-004','C101','Standing Desk','Furniture',799.00,'2024-01-12','Completed','North'),
  ('ORD-005','C104','Headphones','Electronics',199.00,'2024-01-15','Pending','West'),
  ('ORD-006','C105','Keyboard','Electronics',89.00,'2024-01-18','Completed','South'),
  ('ORD-007','C102','Webcam','Electronics',120.00,'2024-01-20','Completed','East'),
  ('ORD-008','C106','Bookshelf','Furniture',250.00,'2024-01-22','Completed','West'),
  ('ORD-009','C107','Monitor 4K','Electronics',549.00,'2024-01-25','Completed','North'),
  ('ORD-010','C108','Laptop Pro','Electronics',8999.00,'2024-01-28','Completed','South');

  SELECT * FROM SALES_ORDERS;

-- Insert sample products
INSERT INTO PRODUCTS VALUES
  ('PRD-001','Laptop Pro','Electronics',800.00,1299.00,45,'TechSource'),
  ('PRD-002','Office Chair','Furniture',150.00,349.00,120,'FurnWorld'),
  ('PRD-003','Wireless Mouse','Electronics',20.00,49.00,300,'TechSource'),
  ('PRD-004','Standing Desk','Furniture',400.00,799.00,60,'FurnWorld'),
  ('PRD-005','Headphones','Electronics',90.00,199.00,200,'SoundCo');
  
SELECT * FROM PRODUCTS;

-- Insert sample customers
INSERT INTO CUSTOMERS VALUES
  ('C101','Alice Johnson','alice@mail.com','New York','Corporate','2022-03-01','Gold'),
  ('C102','Bob Smith','bob@mail.com','Chicago','SMB','2021-07-14','Silver'),
  ('C103','Carol White','carol@mail.com','Houston','Retail','2023-01-20','Bronze'),
  ('C104','David Lee','david@mail.com','Phoenix','Corporate','2022-11-05','Gold'),
  ('C105','Eva Brown','eva@mail.com','Seattle','SMB','2020-05-30','Gold');

SELECT * FROM CUSTOMERS;

ALTER WAREHOUSE CORTEX_WH RESUME;
