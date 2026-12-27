# Olist E-commerce Growth & Customer Experience Analytics

An end-to-end data analytics portfolio project using the Brazilian E-Commerce Public Dataset by Olist. The project studies revenue, product categories, customer retention, seller performance, delivery delays, and customer satisfaction.

## Business question

Which customer, product, seller, and delivery patterns are affecting revenue and customer satisfaction, and what actions should an e-commerce business take next?

## Dataset

The project uses the anonymized [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce). The dataset contains approximately 100,000 orders from 2016–2018 and related order, customer, product, seller, payment, freight, and review information.

Do not commit the raw dataset to this repository. Download it from Kaggle and place the CSV files in a local `data/raw/` directory when reproducing the analysis.

## Tools

- Python and Pandas for cleaning and exploratory analysis
- SQL and DuckDB for relational analysis and KPI calculations
- Power BI for the executive dashboard
- RFM analysis for customer segmentation
- Matplotlib and Seaborn for supporting visual analysis

## Key findings

- The analysis covered 99,441 orders and 112,650 order-item records.
- Health and beauty was the leading product category by product revenue in the prepared category table.
- The customer base was dominated by low-frequency purchasers, creating a retention opportunity.
- At-Risk customers represented substantial historical revenue and were suitable targets for re-engagement campaigns.
- Late orders averaged a 2.57 review score compared with 4.29 for on-time orders.
- Review scores declined as delivery time increased: orders delivered within 7 days averaged 4.41, while orders delivered in 31 or more days averaged 2.18.
- Seller performance should be compared using revenue, order volume, late-delivery rate, delivery time, and review score together.

## Project outputs

The complete portfolio package should contain:

```text
olist-ecommerce-analytics/
├── README.md
├── notebooks/
│   └── olist_analysis.ipynb
├── sql/
│   ├── data_quality_checks.sql
│   ├── sales_analysis.sql
│   ├── customer_analysis.sql
│   ├── delivery_analysis.sql
│   └── seller_analysis.sql
├── dashboard/
│   ├── olist_ecommerce_analytics.pbix
│   └── screenshots/
├── data_dictionary.md
└── docs/
    └── analysis_notes.md
```

The notebook, SQL scripts, Power BI file, and dashboard screenshots should be added from the working Google Colab and Power BI files before describing the repository as fully reproducible.

## Analysis workflow

1. Inspect table grain, keys, data types, and missing values.
2. Convert timestamp fields and calculate delivery days and late-delivery flags.
3. Aggregate item-level revenue to the order level to avoid double-counting orders.
4. Join orders with products, categories, customers, sellers, payments, and reviews.
5. Analyze revenue, categories, monthly trends, delivery performance, and review scores.
6. Create customer-level RFM metrics using `customer_unique_id`.
7. Build Power BI pages for executive KPIs, customer and product growth, and seller operations.
8. Write recommendations supported by the analysis.

## Dashboard pages

### Executive overview

Revenue, delivered orders, average order value, monthly revenue, and monthly delivered orders.

### Customer and product growth

Product-category revenue, customer segment counts, segment revenue, recency, frequency, and monetary value.

### Operations and customer experience

Seller revenue, late-delivery rate, average delivery days, freight, and review-score performance.

## Limitations

The dataset is historical and covers a defined observation period. Delivery performance is recorded at the order level, while an order may contain items from multiple sellers. Seller delivery metrics should therefore be interpreted as order-level performance associated with seller participation. The analysis reports associations between delivery and reviews; it does not establish causation.

## Reproduction

1. Download the dataset from Kaggle.
2. Place the CSV files in `data/raw/`.
3. Open the notebook in Jupyter or Google Colab.
4. Install the packages listed in `requirements.txt` when that file is added.
5. Run the cleaning and analysis cells in order.
6. Open the Power BI file after generating the KPI tables.
