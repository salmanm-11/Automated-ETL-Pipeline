-- ====================================================================
-- Sample Business & Analytical SQL Queries for Retail Sales System
-- Designed for Executive KPI Dashboarding and Deep-Dive Analytics
-- ====================================================================

USE retail_analytics;

-- 1. Executive Summary: Core Business KPIs
SELECT 
    COUNT(DISTINCT order_id) AS total_orders,
    COUNT(DISTINCT customer_id) AS total_unique_customers,
    SUM(quantity) AS total_units_sold,
    ROUND(SUM(net_revenue), 2) AS total_net_revenue,
    ROUND(SUM(profit), 2) AS total_profit,
    ROUND((SUM(profit) / SUM(net_revenue)) * 100, 2) AS overall_profit_margin_pct,
    ROUND(SUM(net_revenue) / COUNT(DISTINCT order_id), 2) AS average_order_value
FROM fact_sales;

-- 2. Monthly Revenue, Profit, and Growth Trend
SELECT 
    YEAR(order_date) AS order_year,
    MONTH(order_date) AS order_month,
    MONTHNAME(order_date) AS month_name,
    COUNT(DISTINCT order_id) AS total_orders,
    ROUND(SUM(net_revenue), 2) AS monthly_revenue,
    ROUND(SUM(profit), 2) AS monthly_profit,
    ROUND((SUM(profit) / SUM(net_revenue)) * 100, 2) AS profit_margin_pct
FROM fact_sales
GROUP BY YEAR(order_date), MONTH(order_date), MONTHNAME(order_date)
ORDER BY order_year, order_month;

-- 3. Top 10 Best-Selling Products by Revenue and Profitability
SELECT 
    p.product_id,
    p.product_name,
    p.category,
    p.sub_category,
    SUM(s.quantity) AS total_units_sold,
    ROUND(SUM(s.net_revenue), 2) AS total_revenue,
    ROUND(SUM(s.profit), 2) AS total_profit,
    ROUND((SUM(s.profit) / SUM(s.net_revenue)) * 100, 2) AS profit_margin_pct
FROM fact_sales s
JOIN dim_products p ON s.product_id = p.product_id
GROUP BY p.product_id, p.product_name, p.category, p.sub_category
ORDER BY total_revenue DESC
LIMIT 10;

-- 4. Category and Sub-Category Performance
SELECT 
    p.category,
    p.sub_category,
    COUNT(DISTINCT s.order_id) AS order_count,
    SUM(s.quantity) AS units_sold,
    ROUND(SUM(s.net_revenue), 2) AS total_revenue,
    ROUND(SUM(s.profit), 2) AS total_profit,
    ROUND(AVG(s.discount), 2) AS avg_discount
FROM fact_sales s
JOIN dim_products p ON s.product_id = p.product_id
GROUP BY p.category, p.sub_category
ORDER BY p.category, total_revenue DESC;

-- 5. Regional and State Sales Performance Breakdown
SELECT 
    region,
    state,
    COUNT(DISTINCT order_id) AS total_orders,
    ROUND(SUM(net_revenue), 2) AS regional_revenue,
    ROUND(SUM(profit), 2) AS regional_profit,
    ROUND(AVG(shipping_cost), 2) AS avg_shipping_cost
FROM fact_sales
GROUP BY region, state
ORDER BY regional_revenue DESC;

-- 6. Customer Segment Performance and Average Basket Size
SELECT 
    c.customer_segment,
    COUNT(DISTINCT c.customer_id) AS total_customers,
    COUNT(DISTINCT s.order_id) AS total_orders,
    ROUND(SUM(s.net_revenue), 2) AS segment_revenue,
    ROUND(SUM(s.profit), 2) AS segment_profit,
    ROUND(SUM(s.net_revenue) / COUNT(DISTINCT s.order_id), 2) AS avg_order_value
FROM fact_sales s
JOIN dim_customers c ON s.customer_id = c.customer_id
GROUP BY c.customer_segment
ORDER BY segment_revenue DESC;

-- 7. Payment Method Distribution Analysis
SELECT 
    payment_method,
    COUNT(sales_id) AS transaction_count,
    ROUND(SUM(total_amount), 2) AS total_amount_processed,
    ROUND((SUM(total_amount) / (SELECT SUM(total_amount) FROM fact_sales)) * 100, 2) AS share_of_revenue_pct
FROM fact_sales
GROUP BY payment_method
ORDER BY total_amount_processed DESC;
