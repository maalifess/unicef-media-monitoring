import pandas as pd
from sqlalchemy import create_engine
from openpyxl import load_workbook
from openpyxl.styles import (
    Font, PatternFill, Alignment, Border, Side
)
from openpyxl.utils import get_column_letter

DB_USER = "postgres"
DB_PASS = "Labali20_04"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "unicef_monitoring"

engine = create_engine(
    f"postgresql+psycopg2://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
)

queries = {
    "2.1 — Orders by Province": """
        SELECT province, COUNT(*) AS total_orders
        FROM ecommerce_orders
        GROUP BY province
        ORDER BY total_orders DESC
    """,
    "2.2 — Revenue by Province": """
        SELECT province, COUNT(*) AS total_orders,
               SUM(total_amount) AS total_revenue,
               ROUND(AVG(total_amount)::numeric, 0) AS avg_order_value
        FROM ecommerce_orders
        WHERE status = 'Delivered'
        GROUP BY province
        ORDER BY total_revenue DESC
    """,
    "2.3 — Revenue by Category": """
        SELECT category, COUNT(*) AS total_orders,
               SUM(total_amount) AS total_revenue,
               ROUND(AVG(unit_price)::numeric, 0) AS avg_unit_price,
               SUM(quantity) AS total_units_sold
        FROM ecommerce_orders
        WHERE status = 'Delivered'
        GROUP BY category
        ORDER BY total_revenue DESC
    """,
    "2.4 — Cities Above 500k": """
        SELECT city, COUNT(*) AS total_orders,
               SUM(total_amount) AS total_revenue
        FROM ecommerce_orders
        WHERE status = 'Delivered'
        GROUP BY city
        HAVING SUM(total_amount) > 500000
        ORDER BY total_revenue DESC
    """,
    "2.5 — Province x Category": """
        SELECT province, category, COUNT(*) AS total_orders,
               SUM(total_amount) AS total_revenue,
               ROUND(AVG(total_amount)::numeric, 0) AS avg_order_value,
               SUM(quantity) AS units_sold,
               COUNT(CASE WHEN is_repeat_customer = true THEN 1 END) AS repeat_customers
        FROM ecommerce_orders
        WHERE status = 'Delivered'
        GROUP BY province, category
        ORDER BY province, total_revenue DESC
    """,
    "2.6 — Payment Methods": """
        SELECT payment_method, COUNT(*) AS total_orders,
               SUM(total_amount) AS total_revenue,
               ROUND(AVG(total_amount)::numeric, 0) AS avg_order_value
        FROM ecommerce_orders
        WHERE status = 'Delivered'
        GROUP BY payment_method
        ORDER BY total_orders DESC
    """,
    "2.7 — Monthly Revenue": """
        SELECT TO_CHAR(order_date, 'YYYY-MM') AS month,
               COUNT(*) AS total_orders,
               SUM(total_amount) AS total_revenue
        FROM ecommerce_orders
        WHERE status = 'Delivered'
        GROUP BY TO_CHAR(order_date, 'YYYY-MM')
        ORDER BY month ASC
    """,
    "2.8 — Repeat vs New": """
        SELECT is_repeat_customer, COUNT(*) AS total_orders,
               SUM(total_amount) AS total_revenue,
               ROUND(AVG(total_amount)::numeric, 0) AS avg_order_value
        FROM ecommerce_orders
        WHERE status = 'Delivered'
        GROUP BY is_repeat_customer
        ORDER BY total_revenue DESC
    """,
    "2.9 — Order Status": """
        SELECT status, COUNT(*) AS total_orders,
               ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER(), 1) AS percentage
        FROM ecommerce_orders
        GROUP BY status
        ORDER BY total_orders DESC
    """,
    "2.10 — Age Groups": """
        SELECT CASE
                 WHEN customer_age BETWEEN 18 AND 25 THEN '18-25'
                 WHEN customer_age BETWEEN 26 AND 35 THEN '26-35'
                 WHEN customer_age BETWEEN 36 AND 45 THEN '36-45'
                 ELSE '46+'
               END AS age_group,
               COUNT(*) AS total_orders,
               SUM(total_amount) AS total_revenue,
               ROUND(AVG(total_amount)::numeric, 0) AS avg_order_value
        FROM ecommerce_orders
        WHERE status = 'Delivered'
        GROUP BY CASE
                   WHEN customer_age BETWEEN 18 AND 25 THEN '18-25'
                   WHEN customer_age BETWEEN 26 AND 35 THEN '26-35'
                   WHEN customer_age BETWEEN 36 AND 45 THEN '36-45'
                   ELSE '46+'
                 END
        ORDER BY total_revenue DESC
    """,
}

# --- Color palette ---
HEADER_FILLS = [
    "1D6A8F",  # teal blue
    "6B4FA0",  # purple
    "1A7A5E",  # green
    "C05428",  # coral
    "1A5C99",  # blue
    "8B4C6E",  # pink
    "5A7A2A",  # olive
    "B07020",  # amber
    "8F2020",  # red
    "3A6B8F",  # steel blue
]

BAND_FILLS = [
    "E8F4F8", "F0EAF8", "E8F5F0", "FAEEE8",
    "E8F0F8", "F5EAF0", "F0F5E8", "FAF3E8",
    "F8EAEA", "EAF1F8",
]

WHITE   = "FFFFFF"
DARK    = "1E1E1E"

def make_border(color="CCCCCC"):
    s = Side(style="thin", color=color)
    return Border(left=s, right=s, top=s, bottom=s)

def make_fill(hex_color):
    return PatternFill("solid", start_color=hex_color, fgColor=hex_color)

output_path = r"D:\DataAnalysisProject\Week1\week1_results.xlsx"

# --- First pass: write all dataframes to a temp file ---
temp_path = r"D:\DataAnalysisProject\Week1\_temp_results.xlsx"

print("Running queries...\n")
dataframes = {}
for title, query in queries.items():
    df = pd.read_sql(query, engine)
    dataframes[title] = df
    print(f"  {title} — {len(df)} rows")

# Write to single sheet stacked
with pd.ExcelWriter(temp_path, engine="openpyxl") as writer:
    wb = writer.book
    ws = wb.create_sheet("E-Commerce Analysis")

    current_row = 1

    for i, (title, df) in enumerate(dataframes.items()):
        color_idx = i % len(HEADER_FILLS)
        hdr_color  = HEADER_FILLS[color_idx]
        band_color = BAND_FILLS[color_idx]

        # --- Section title ---
        ws.row_dimensions[current_row].height = 28
        title_cell = ws.cell(row=current_row, column=1, value=title)
        title_cell.font      = Font(name="Arial", bold=True, size=13, color=WHITE)
        title_cell.fill      = make_fill(hdr_color)
        title_cell.alignment = Alignment(horizontal="left", vertical="center",
                                         indent=1)
        # Merge title across columns
        num_cols = len(df.columns)
        if num_cols > 1:
            ws.merge_cells(
                start_row=current_row, start_column=1,
                end_row=current_row,   end_column=num_cols
            )
        current_row += 1

        # --- Column headers ---
        ws.row_dimensions[current_row].height = 20
        for col_idx, col_name in enumerate(df.columns, start=1):
            cell = ws.cell(row=current_row, column=col_idx,
                           value=col_name.replace("_", " ").title())
            cell.font      = Font(name="Arial", bold=True, size=10, color=WHITE)
            cell.fill      = make_fill(hdr_color)
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border    = make_border(hdr_color)
        current_row += 1

        # --- Data rows ---
        for row_idx, row in df.iterrows():
            is_even = (row_idx % 2 == 0)
            row_fill = make_fill(band_color) if is_even else make_fill(WHITE)
            ws.row_dimensions[current_row].height = 18

            for col_idx, value in enumerate(row, start=1):
                cell = ws.cell(row=current_row, column=col_idx, value=value)
                cell.font      = Font(name="Arial", size=10, color=DARK)
                cell.fill      = row_fill
                cell.alignment = Alignment(horizontal="center", vertical="center")
                cell.border    = make_border("DDDDDD")

                # Format numbers with commas
                if isinstance(value, (int, float)) and col_idx > 1:
                    cell.number_format = "#,##0"

            current_row += 1

        # --- Spacer row ---
        current_row += 2

    # --- Auto-size columns ---
    col_widths = {}
    for row in ws.iter_rows():
        for cell in row:
            if cell.value and not isinstance(cell, type(None)):
                col_letter = get_column_letter(cell.column)
                text_len = len(str(cell.value)) + 4
                if col_letter not in col_widths or col_widths[col_letter] < text_len:
                    col_widths[col_letter] = text_len

    for col_letter, width in col_widths.items():
        ws.column_dimensions[col_letter].width = min(width, 35)

    # --- Freeze top row ---
    ws.freeze_panes = "A2"

    # Remove default empty sheet
    if "Sheet" in wb.sheetnames:
        del wb["Sheet"]

    wb.save(output_path)

import os
if os.path.exists(temp_path):
    os.remove(temp_path)

print(f"\nDone! Formatted file saved to:\n{output_path}")