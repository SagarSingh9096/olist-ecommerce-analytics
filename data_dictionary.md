# Data dictionary

## Core tables

| Table | Grain | Important fields | Purpose |
|---|---|---|---|
| Orders | One row per order | `order_id`, `customer_id`, `order_status`, purchase and delivery timestamps | Order lifecycle and delivery analysis |
| Order items | One row per item in an order | `order_id`, `product_id`, `seller_id`, `price`, `freight_value` | Product, seller, and revenue analysis |
| Customers | One row per customer-order record | `customer_id`, `customer_unique_id`, location fields | Customer identity and retention analysis |
| Products | One row per product | `product_id`, category and dimension fields | Product-category analysis |
| Sellers | One row per seller | `seller_id`, location fields | Seller performance analysis |
| Payments | One or more rows per order | `order_id`, payment type, installments, value | Payment analysis |
| Reviews | Review records linked to orders | `order_id`, `review_score` | Customer satisfaction analysis |

## Derived metrics

- `item_revenue = price + freight_value`
- `delivery_days = delivered_customer_date - purchase_timestamp`
- `is_late = delivered_customer_date > estimated_delivery_date`
- `product_revenue = sum(price)`
- `total_order_value = product_revenue + freight_revenue`
- `recency = analysis_date - last_purchase`
- `frequency = number of distinct orders per customer`
- `monetary = total delivered order value per customer`

## Important modeling rules

- Use `customer_unique_id` for repeat-purchase analysis.
- Aggregate order-item revenue before joining it to the order table.
- Use delivered orders for product revenue reporting.
- Use orders with a recorded delivery date for delivery-time metrics.
- Aggregate reviews to one row per `order_id` before joining reviews to orders.
- Treat cancelled, unavailable, processing, shipped, invoiced, created, and approved orders separately from delivered orders.
