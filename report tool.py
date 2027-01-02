import argparse
import pandas as pd

def clean_dataframe(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    report = {
        "rows_before": len(df),
        "columns_before": len(df.columns),
        "missing_before": int(df.isna().sum().sum()),
        "duplicates_removed": int(df.duplicated().sum()),
    }

    df = df.copy()

    # Standardize column names: " First Name " -> "first_name"
    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(r"[^a-z0-9]+", "_", regex=True)
        .str.strip("_")
    )

    # Trim whitespace in text columns and turn empty strings into NaN
    for col in df.select_dtypes(include="object").columns:
        df[col] = df[col].astype("string").str.strip()
        df[col] = df[col].replace("", pd.NA)

    # Try converting numeric-looking columns
    for col in df.columns:
        converted = pd.to_numeric(df[col], errors="ignore")
        df[col] = converted

    # Drop exact duplicates and fully empty rows/columns
    df = df.drop_duplicates()
    df = df.dropna(how="all").dropna(axis=1, how="all")

    # Fill missing values: median for numbers, "Unknown" for text
    for col in df.columns:
        if pd.api.types.is_numeric_dtype(df[col]):
            df[col] = df[col].fillna(df[col].median())
        else:
            df[col] = df[col].fillna("Unknown")

    report.update({
        "rows_after": len(df),
        "columns_after": len(df.columns),
        "missing_after": int(df.isna().sum().sum()),
        "columns": list(df.columns),
    })
    return df, report

def write_report(report: dict, df: pd.DataFrame, path: str) -> None:
    lines = [
        "# Data Cleaning Report",
        "",
        f"- Rows: {report['rows_before']} -> {report['rows_after']}",
        f"- Columns: {report['columns_before']} -> {report['columns_after']}",
        f"- Missing values: {report['missing_before']} -> {report['missing_after']}",
        f"- Duplicates removed: {report['duplicates_removed']}",
        "",
        "## Columns",
        *[f"- {c} ({df[c].dtype})" for c in df.columns],
        "",
        "## Summary statistics",
        "",
        df.describe(include="all").fillna("").to_markdown(),
    ]
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

def main():
    parser = argparse.ArgumentParser(description="Clean a CSV and generate a report")
    parser.add_argument("input", help="Input CSV file")
    parser.add_argument("-o", "--output", default="cleaned.csv")
    parser.add_argument("-r", "--report", default="report.md")
    args = parser.parse_args()

    df = pd.read_csv(args.input)
    cleaned, report = clean_dataframe(df)
    cleaned.to_csv(args.output, index=False)
    write_report(report, cleaned, args.report)
    print(f"Cleaned data: {args.output}")
    print(f"Report: {args.report}")
    print(report)

if __name__ == "__main__":
    main()