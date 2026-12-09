-- Oracle 19c/21c/XE. Star schema for the Sales Performance Dashboard.
-- Run as your schema user, e.g. SQL> @01_create_tables.sql
BEGIN
  FOR t IN (SELECT table_name FROM user_tables WHERE table_name IN ('FACT_SALES','DIM_DATE','DIM_PRODUCT','DIM_GEOGRAPHY','DIM_CUSTOMER','STG_SALES_CLEAN')) LOOP
    EXECUTE IMMEDIATE 'DROP TABLE '||t.table_name||' CASCADE CONSTRAINTS PURGE';
  END LOOP;
END;
/
CREATE TABLE dim_date (
  date_key   NUMBER(8)    CONSTRAINT pk_dim_date PRIMARY KEY,   -- YYYYMMDD
  full_date  DATE         NOT NULL,
  year       NUMBER(4)    NOT NULL,
  quarter    VARCHAR2(2)  NOT NULL,
  month_num  NUMBER(2)    NOT NULL,
  month_name VARCHAR2(3)  NOT NULL,
  day_name   VARCHAR2(3)  NOT NULL
);
CREATE TABLE dim_product (
  product_key  NUMBER(6)     CONSTRAINT pk_dim_product PRIMARY KEY,
  category     VARCHAR2(50)  NOT NULL,
  product_name VARCHAR2(100) NOT NULL
);
CREATE TABLE dim_geography (
  geo_key NUMBER(4)    CONSTRAINT pk_dim_geo PRIMARY KEY,
  region  VARCHAR2(20) NOT NULL CONSTRAINT ck_region CHECK (region IN ('North','South','East','West')),
  city    VARCHAR2(50) NOT NULL
);
CREATE TABLE dim_customer (
  customer_key NUMBER(8)    CONSTRAINT pk_dim_customer PRIMARY KEY,
  customer_id  VARCHAR2(12) NOT NULL CONSTRAINT uq_customer_id UNIQUE,
  segment      VARCHAR2(20) NOT NULL
);
CREATE TABLE fact_sales (
  order_id     VARCHAR2(12) CONSTRAINT pk_fact_sales PRIMARY KEY,
  date_key     NUMBER(8)    NOT NULL CONSTRAINT fk_fs_date REFERENCES dim_date(date_key),
  customer_key NUMBER(8)    NOT NULL CONSTRAINT fk_fs_cust REFERENCES dim_customer(customer_key),
  product_key  NUMBER(6)    NOT NULL CONSTRAINT fk_fs_prod REFERENCES dim_product(product_key),
  geo_key      NUMBER(4)    NOT NULL CONSTRAINT fk_fs_geo  REFERENCES dim_geography(geo_key),
  payment_mode VARCHAR2(20),
  unit_price   NUMBER(10,2) NOT NULL,
  quantity     NUMBER(3)    NOT NULL CONSTRAINT ck_qty CHECK (quantity > 0),
  discount     NUMBER(3,2)  NOT NULL CONSTRAINT ck_disc CHECK (discount BETWEEN 0 AND 1),
  sales        NUMBER(12,2) NOT NULL CONSTRAINT ck_sales CHECK (sales >= 0)
);
CREATE INDEX ix_fs_date ON fact_sales(date_key);
CREATE INDEX ix_fs_prod ON fact_sales(product_key);
CREATE INDEX ix_fs_geo  ON fact_sales(geo_key);
CREATE INDEX ix_fs_cust ON fact_sales(customer_key);
