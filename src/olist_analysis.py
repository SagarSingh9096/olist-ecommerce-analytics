"""Reproducible Olist e-commerce analysis pipeline.

Download the Olist CSV files from Kaggle and place them in data/raw/ before running:
    python src/olist_analysis.py

The script writes dashboard-ready KPI tables to data/processed/.
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"
OUT.mkdir(parents=True, exist_ok=True)


def load_tables():
    names = {
        "orders": "olist_orders_dataset.csv",
        "items": "olist_order_items_dataset.csv",
        "customers": "olist_customers_dataset.csv",
        "products": "olist_products_dataset.csv",
        "sellers": "olist_sellers_dataset.csv",
        "reviews": "olist_order_reviews_dataset.csv",
        "translation": "product_category_name_translation.csv",
    }
    return {key: pd.read_csv(RAW / filename) for key, filename in names.items()}


def prepare_orders(orders):
    date_columns = [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ]
    for column in date_columns:
        orders[column] = pd.to_datetime(orders[column], errors="coerce")
    orders["delivery_days"] = (
        orders["order_delivered_customer_date"]
        - orders["order_purchase_timestamp"]
    ).dt.days
    orders["is_late"] = (
        orders["order_delivered_customer_date"]
        > orders["order_estimated_delivery_date"]
    )
    return orders


def build_order_revenue(orders, items):
    items = items.copy()
    items["item_revenue"] = items["price"] + items["freight_value"]
    order_revenue = (
        items.groupby("order_id")
        .agg(
            product_revenue=("price", "sum"),
            freight_revenue=("freight_value", "sum"),
            total_revenue=("item_revenue", "sum"),
            item_count=("order_item_id", "count"),
        )
        .reset_index()
    )
    return orders.merge(order_revenue, on="order_id", how="left"), items


def build_category_kpis(orders, items, products, translation):
    products = products.merge(translation, on="product_category_name", how="left")
    products["product_category_name_english"] = products[
        "product_category_name_english"
    ].fillna("Unknown")
    detail = items.merge(
        products[["product_id", "product_category_name_english"]],
        on="product_id",
        how="left",
    ).merge(orders[["order_id", "order_status"]], on="order_id", how="left")
    detail = detail[detail["order_status"] == "delivered"].copy()
    result = (
        detail.groupby("product_category_name_english")
        .agg(
            product_revenue=("price", "sum"),
            freight=("freight_value", "sum"),
            items_sold=("order_item_id", "count"),
            unique_orders=("order_id", "nunique"),
        )
        .reset_index()
    )
    result["average_order_value"] = result["product_revenue"] / result["unique_orders"]
    return result.sort_values("product_revenue", ascending=False)


def build_customer_segments(orders, customers):
    delivered = orders[
        (orders["order_status"] == "delivered")
        & orders["total_revenue"].notna()
    ].copy()
    delivered = delivered.merge(
        customers[["customer_id", "customer_unique_id"]],
        on="customer_id",
        how="left",
    )
    analysis_date = delivered["order_purchase_timestamp"].max()
    rfm = (
        delivered.groupby("customer_unique_id")
        .agg(
            last_purchase=("order_purchase_timestamp", "max"),
            frequency=("order_id", "nunique"),
            monetary=("total_revenue", "sum"),
        )
        .reset_index()
    )
    rfm["recency"] = (analysis_date - rfm["last_purchase"]).dt.days
    rfm["recency_score"] = pd.qcut(
        rfm["recency"], 5, labels=[5, 4, 3, 2, 1], duplicates="drop"
    ).astype(int)
    rfm["frequency_score"] = pd.qcut(
        rfm["frequency"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]
    ).astype(int)
    rfm["monetary_score"] = pd.qcut(
        rfm["monetary"], 5, labels=[1, 2, 3, 4, 5], duplicates="drop"
    ).astype(int)

    def segment(row):
        if row.recency_score >= 4 and row.frequency_score >= 4 and row.monetary_score >= 4:
            return "Champions"
        if row.recency_score >= 4 and row.monetary_score >= 4:
            return "Recent High Value"
        if row.recency_score <= 2 and row.frequency_score >= 3:
            return "At Risk"
        if row.frequency_score == 1 and row.monetary_score >= 4:
            return "High Value One-Time / Lapsed"
        if row.recency_score <= 2:
            return "Inactive"
        return "Regular"

    rfm["segment"] = rfm.apply(segment, axis=1)
    return (
        rfm.groupby("segment")
        .agg(
            customers=("customer_unique_id", "nunique"),
            average_monetary=("monetary", "mean"),
            total_revenue=("monetary", "sum"),
            average_frequency=("frequency", "mean"),
            average_recency=("recency", "mean"),
        )
        .reset_index()
        .sort_values("total_revenue", ascending=False)
    )


def main():
    tables = load_tables()
    orders = prepare_orders(tables["orders"])
    orders, items = build_order_revenue(orders, tables["items"])
    delivered = orders[orders["order_status"] == "delivered"].copy()
    delivered["order_month"] = delivered["order_purchase_timestamp"].dt.to_period("M").astype(str)
    monthly = (
        delivered.groupby("order_month")
        .agg(
            revenue=("product_revenue", "sum"),
            freight=("freight_revenue", "sum"),
            total_order_value=("total_revenue", "sum"),
            orders=("order_id", "nunique"),
            items_sold=("item_count", "sum"),
        )
        .reset_index()
    )
    monthly["average_order_value"] = monthly["total_order_value"] / monthly["orders"]
    category = build_category_kpis(orders, items, tables["products"], tables["translation"])
    segments = build_customer_segments(orders, tables["customers"])
    monthly.to_csv(OUT / "monthly_kpis.csv", index=False)
    category.to_csv(OUT / "category_kpis.csv", index=False)
    segments.to_csv(OUT / "customer_segment_kpis.csv", index=False)
    orders.to_csv(OUT / "orders_enriched.csv", index=False)
    print(f"Wrote processed files to {OUT}")


if __name__ == "__main__":
    main()
