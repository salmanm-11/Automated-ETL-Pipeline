-- ====================================================================
-- Database Schema: Retail Sales Analytics System
-- Target Database: retail_analytics
-- Engine: InnoDB, Charset: utf8mb4
-- ====================================================================

CREATE DATABASE IF NOT EXISTS retail_analytics
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

USE retail_analytics;

-- 1. Customers Dimension Table
CREATE TABLE IF NOT EXISTS dim_customers (
    customer_id VARCHAR(50) NOT NULL PRIMARY KEY,
    customer_name VARCHAR(150) NOT NULL,
    customer_segment VARCHAR(50) DEFAULT 'Standard',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_cust_segment (customer_segment)
) ENGINE=InnoDB;

-- 2. Products Dimension Table
CREATE TABLE IF NOT EXISTS dim_products (
    product_id VARCHAR(50) NOT NULL PRIMARY KEY,
    product_name VARCHAR(255) NOT NULL,
    category VARCHAR(100) NOT NULL,
    sub_category VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_prod_category (category),
    INDEX idx_prod_subcat (sub_category)
) ENGINE=InnoDB;

-- 3. Geography Dimension Table
CREATE TABLE IF NOT EXISTS dim_geography (
    geo_id INT AUTO_INCREMENT PRIMARY KEY,
    region VARCHAR(50) NOT NULL,
    state VARCHAR(100) NOT NULL,
    city VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_geo_location (region, state, city)
) ENGINE=InnoDB;

-- 4. Retail Sales Fact Table
CREATE TABLE IF NOT EXISTS fact_sales (
    sales_id BIGINT AUTO_INCREMENT PRIMARY KEY,
    order_id VARCHAR(50) NOT NULL,
    order_date DATE NOT NULL,
    customer_id VARCHAR(50) NOT NULL,
    product_id VARCHAR(50) NOT NULL,
    region VARCHAR(50) NOT NULL,
    city VARCHAR(100) NOT NULL,
    state VARCHAR(100) NOT NULL,
    quantity INT NOT NULL,
    unit_price DECIMAL(10, 2) NOT NULL,
    discount DECIMAL(5, 2) DEFAULT 0.00,
    shipping_cost DECIMAL(10, 2) DEFAULT 0.00,
    gross_revenue DECIMAL(12, 2) NOT NULL,
    discount_amount DECIMAL(12, 2) DEFAULT 0.00,
    net_revenue DECIMAL(12, 2) NOT NULL,
    cogs DECIMAL(12, 2) NOT NULL,
    profit DECIMAL(12, 2) NOT NULL,
    profit_margin_pct DECIMAL(5, 2) DEFAULT 0.00,
    total_amount DECIMAL(12, 2) NOT NULL,
    payment_method VARCHAR(50) DEFAULT 'Not Specified',
    source_file VARCHAR(150),
    loaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Constraints & Keys to prevent duplicate insertion
    CONSTRAINT uq_order_product UNIQUE (order_id, product_id, customer_id),
    CONSTRAINT fk_sales_customer FOREIGN KEY (customer_id) REFERENCES dim_customers (customer_id) ON DELETE CASCADE,
    CONSTRAINT fk_sales_product FOREIGN KEY (product_id) REFERENCES dim_products (product_id) ON DELETE CASCADE,
    
    INDEX idx_order_date (order_date),
    INDEX idx_order_id (order_id),
    INDEX idx_region (region),
    INDEX idx_payment (payment_method)
) ENGINE=InnoDB;

-- 5. Staging / Unified Analytics View
-- Facilitates fast and simple connectivity for Power BI direct queries
CREATE OR REPLACE VIEW vw_retail_sales_analytics AS
SELECT 
    s.sales_id,
    s.order_id,
    s.order_date,
    YEAR(s.order_date) AS order_year,
    MONTH(s.order_date) AS order_month,
    MONTHNAME(s.order_date) AS order_month_name,
    QUARTER(s.order_date) AS order_quarter,
    c.customer_id,
    c.customer_name,
    c.customer_segment,
    p.product_id,
    p.product_name,
    p.category,
    p.sub_category,
    s.region,
    s.state,
    s.city,
    s.payment_method,
    s.quantity,
    s.unit_price,
    s.discount,
    s.shipping_cost,
    s.gross_revenue,
    s.discount_amount,
    s.net_revenue,
    s.cogs,
    s.profit,
    s.profit_margin_pct,
    s.total_amount,
    s.loaded_at
FROM fact_sales s
JOIN dim_customers c ON s.customer_id = c.customer_id
JOIN dim_products p ON s.product_id = p.product_id;
