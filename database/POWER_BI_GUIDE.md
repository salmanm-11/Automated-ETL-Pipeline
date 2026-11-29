# Power BI Integration & Dashboard Design Guide

This guide details how to connect **Power BI Desktop** to the MySQL Data Warehouse (or pre-cleaned processed files) and build an executive retail analytics dashboard.

---

## 1. Connecting Power BI Desktop to MySQL

### Prerequisites
- Install **Power BI Desktop** (free from Microsoft Store or web installer).
- Install the **MySQL Connector/NET** (version 8.0.x or later) or MySQL ODBC Driver on Windows.

### Connection Steps
1. Open **Power BI Desktop**.
2. Click **Get Data** > Select **MySQL database** > Click **Connect**.
3. In the MySQL Connection Dialog:
   - **Server**: `localhost:3306`
   - **Database**: `retail_analytics`
   - **Data Connectivity mode**: 
     - Choose **Import** (recommended for best dashboard performance and DAX modeling).
     - Or choose **DirectQuery** if you require real-time database queries on every filter interaction.
4. When prompted for credentials:
   - Select **Database** authentication tab.
   - Enter your MySQL Username (e.g., `root`) and Password from your `.env` file.
5. In the **Navigator** window:
   - Select the unified view: `vw_retail_sales_analytics` (or select `dim_customers`, `dim_products`, and `fact_sales`).
   - Click **Transform Data** (Power Query) to verify data types or **Load** to ingest immediately.

*(Alternative offline mode)*: If MySQL is running in Docker or not yet configured on your local machine, click **Get Data** > **Text/CSV** > select `data/processed/cleaned_retail_sales.csv`.

---

## 2. Data Modeling & Relationships (Star Schema)

If you load the individual relational tables, verify the relationships in Power BI's **Model View**:

```
           +-----------------------+
           |     dim_customers     |
           |-----------------------|
           | * customer_id (PK)    |
           |   customer_name       |
           |   customer_segment    |
           +-----------+-----------+
                       | 1
                       |
                       | *
+----------------------+----------------------+-----------------------+
|                      |                      |                       |
|           +----------v-----------+          |          +------------v----------+
|           |      fact_sales      |          |          |     dim_geography     |
|           |----------------------|          |          |-----------------------|
|           | * sales_id (PK)      |          |          | * geo_id (PK)         |
|           |   order_id           |          |          |   region              |
|           |   order_date         |          |          |   state               |
|           |   customer_id (FK)   |          |          |   city                |
|           |   product_id (FK)    |          |          +-----------------------+
|           |   quantity           |          |
|           |   unit_price         |          |
|           |   gross_revenue      |          |
|           |   discount_amount    |          |
|           |   net_revenue        |          |
|           |   cogs               |          |
|           |   profit             |          |
|           |   profit_margin_pct  |          |
|           |   total_amount       |          |
|           +----------^-----------+          |
|                      |                      |
|                      | *                    |
|                      |                      |
|                      | 1                    |
+----------------------+----------------------+
                       |
           +-----------+-----------+
           |     dim_products      |
           |-----------------------|
           | * product_id (PK)     |
           |   product_name        |
           |   category            |
           |   sub_category        |
           +-----------------------+
```

---

## 3. Recommended DAX KPI Measures

Create a dedicated **Measures Table** in Power BI and paste the following verified DAX expressions:

### 1. Total Net Revenue
```dax
Total Revenue = SUM(fact_sales[net_revenue])
```

### 2. Total Profit
```dax
Total Profit = SUM(fact_sales[profit])
```

### 3. Profit Margin %
```dax
Profit Margin % = 
DIVIDE(
    [Total Profit], 
    [Total Revenue], 
    0
)
```

### 4. Total Orders
```dax
Total Orders = DISTINCTCOUNT(fact_sales[order_id])
```

### 5. Average Order Value (AOV)
```dax
Average Order Value = 
DIVIDE(
    [Total Revenue], 
    [Total Orders], 
    0
)
```

### 6. Total Units Sold
```dax
Total Units Sold = SUM(fact_sales[quantity])
```

### 7. Total Discount Amount Given
```dax
Total Discount Given = SUM(fact_sales[discount_amount])
```

---

## 4. Visual Dashboard Layout & Recommended Visuals

### Top KPI Banner (Card Visuals)
- **Card 1**: `Total Revenue` (Formatted as Currency: `$#,##0`)
- **Card 2**: `Total Profit` (Formatted as Currency)
- **Card 3**: `Profit Margin %` (Formatted as Percentage: `0.0%`)
- **Card 4**: `Total Orders` (Integer with comma separator)
- **Card 5**: `Average Order Value` (Currency: `$#,##0.00`)

### Visual 1: Monthly Sales & Profit Trend (Area / Line Chart)
- **X-Axis**: `order_date` (Hierarchy: Year > Month)
- **Y-Axis**: `Total Revenue`
- **Secondary Y-Axis**: `Total Profit`

### Visual 2: Product Performance & Category Breakdown (Stacked Bar Chart)
- **Y-Axis**: `category` & `sub_category`
- **X-Axis**: `Total Revenue`
- **Tooltips**: `Profit Margin %`, `Total Units Sold`

### Visual 3: Regional Sales Distribution (Filled Map / Treemap)
- **Location**: `state` or `region`
- **Values / Size**: `Total Revenue`
- **Color saturation**: `Profit Margin %`

### Visual 4: Customer Segment Share (Donut Chart)
- **Legend**: `customer_segment`
- **Values**: `Total Revenue`

### Visual 5: Payment Method Breakdown (Clustered Column Chart)
- **X-Axis**: `payment_method`
- **Y-Axis**: `Total Orders` & `Total Revenue`

### Interactive Slicers (Top/Left Bar)
- Date Range Slider (`order_date`)
- Region Dropdown (`region`)
- Category Dropdown (`category`)
- Customer Segment Tiles (`customer_segment`)
