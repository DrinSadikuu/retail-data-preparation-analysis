import pandas as pd
from pathlib import Path
from math import isclose

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_PATH = BASE_DIR / "data/raw/Online Retail.xlsx"
OUTPUT_PATH = BASE_DIR / "data/processed/retail_cleaned.csv"


def extract():
    return pd.read_excel(RAW_PATH, sheet_name="Online Retail")


def transform(df):
    df_clean = df.copy()

    # Remove duplicates
    df_clean = df_clean.drop_duplicates()

    # Standardize data types
    df_clean["InvoiceNo"] = df_clean["InvoiceNo"].astype("string")
    df_clean["StockCode"] = df_clean["StockCode"].astype("string")
    df_clean["CustomerID"] = df_clean["CustomerID"].astype("Int64")

    # Product name enrichment
    special_codes = ["POST", "DOT", "M", "AMAZONFEE", "B", "S"]

    product_sales = df_clean[
        (df_clean["Quantity"] > 0) &
        (df_clean["UnitPrice"] > 0) &
        (df_clean["Description"].notna()) &
        (~df_clean["StockCode"].str.upper().isin(special_codes))
    ]

    product_mapping = product_sales.groupby("StockCode")["Description"].agg(
        lambda x: x.mode().iloc[0]
    )

    df_clean["ProductName"] = df_clean["StockCode"].map(product_mapping)

    # Standardize country names
    country_mapping = {
        "EIRE": "Ireland",
        "RSA": "South Africa",
        "USA": "United States",
        "Unspecified": "Unknown"
    }

    df_clean["Country"] = (
        df_clean["Country"].str.strip().replace(country_mapping)
    )

    # Transaction classification
    df_clean["TransactionType"] = "OTHER"

    def classify(condition, transaction_type):
        df_clean.loc[
            (df_clean["TransactionType"] == "OTHER") & condition,
            "TransactionType"
        ] = transaction_type

    classify(
        df_clean["InvoiceNo"].str.startswith("A"),
        "FINANCIAL_ADJUSTMENT"
    )

    classify(
        (df_clean["InvoiceNo"].str.startswith("C")) &
        (df_clean["Quantity"] < 0) &
        (df_clean["ProductName"].notna()),
        "CANCELLATION"
    )

    classify(
        (df_clean["Quantity"] < 0) &
        (df_clean["UnitPrice"] == 0) &
        (~df_clean["InvoiceNo"].str.startswith("C")),
        "INVENTORY_ADJUSTMENT"
    )

    classify(
        df_clean["StockCode"].isin(["POST", "DOT"]),
        "SHIPPING"
    )

    classify(
        df_clean["StockCode"] == "AMAZONFEE",
        "MARKETPLACE_FEE"
    )

    classify(
        df_clean["StockCode"].str.upper() == "M",
        "MANUAL_OPERATION"
    )

    classify(df_clean["StockCode"] == "D", "DISCOUNT")

    classify(df_clean["StockCode"] == "S", "SAMPLE")

    classify(df_clean["UnitPrice"] == 0, "ZERO_PRICE")

    classify(
        (df_clean["Quantity"] > 0) &
        (df_clean["UnitPrice"] > 0) &
        (df_clean["ProductName"].notna()) &
        (~df_clean["InvoiceNo"].str.startswith(("C", "A"))),
        "SALE"
    )

    # Remaining product cancellations
    classify(
        (df_clean["InvoiceNo"].str.startswith("C")) &
        (df_clean["Quantity"] < 0) &
        (df_clean["UnitPrice"] > 0) &
        (df_clean["Description"].notna()),
        "CANCELLATION"
    )

    # Create derived columns
    df_clean["TotalAmount"] = (
        df_clean["Quantity"] * df_clean["UnitPrice"]
    )

    df_clean["Year"] = df_clean["InvoiceDate"].dt.year
    df_clean["Month"] = df_clean["InvoiceDate"].dt.month
    df_clean["YearMonth"] = df_clean["InvoiceDate"].dt.to_period("M")

    return df_clean


def validate(df, df_clean):
    duplicate_rows = df[df.duplicated()]

    expected_rows = len(df) - len(duplicate_rows)

    if len(df_clean) != expected_rows:
        raise ValueError("Unexpected number of rows")

    if df_clean.duplicated().any():
        raise ValueError("Duplicate records detected")

    if (df_clean["TransactionType"] == "OTHER").any():
        raise ValueError("Unclassified transactions detected")

    if df_clean["TotalAmount"].isna().any():
        raise ValueError("Missing transaction amounts detected")

    # Financial reconciliation
    original_amount = (df["Quantity"] * df["UnitPrice"]).sum()

    duplicate_amount = (
        duplicate_rows["Quantity"] * duplicate_rows["UnitPrice"]
    ).sum()

    cleaned_amount = df_clean["TotalAmount"].sum()

    if not isclose(
        original_amount - duplicate_amount,
        cleaned_amount,
        rel_tol=0,
        abs_tol=0.01
    ):
        raise ValueError("Financial reconciliation failed")

    print("All validation checks passed")


def load(df_clean):
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    df_clean.to_csv(OUTPUT_PATH, index=False)


def main():
    print("Extracting data...")
    df = extract()

    print("Transforming data...")
    df_clean = transform(df)

    print("Validating data...")
    validate(df, df_clean)

    print("Saving cleaned data...")
    load(df_clean)

    print("Original rows:", len(df))
    print("Cleaned rows:", len(df_clean))
    print("Pipeline completed successfully!")


if __name__ == "__main__":
    main()