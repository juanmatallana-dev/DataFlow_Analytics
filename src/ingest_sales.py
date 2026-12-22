import csv
from datetime import datetime


def process_sales(file_path="data/raw/sales.csv"):
    """
    Read and validate sales data from a CSV file.
    """
    total_revenue = 0
    processed_sales = []
    invalid_sales = []
    processed_sale_ids = set()

    with open(file_path, "r", newline="", encoding="utf-8") as file:
        reader = csv.reader(file)
        next(reader, None)

        for row in reader:
            errors = []

            if len(row) < 7:
                errors.append("Row incomplete.")

            elif len(row) > 7:
                errors.append("Row contains extra columns.")

            if errors:
                invalid_sales.append({
                    "sale_id": row[0] if len(row) > 0 else "",
                    "date": row[1] if len(row) > 1 else "",
                    "customer": row[2] if len(row) > 2 else "",
                    "city": row[3] if len(row) > 3 else "",
                    "product": row[4] if len(row) > 4 else "",
                    "quantity": row[5] if len(row) > 5 else "",
                    "unit_price": row[6] if len(row) > 6 else "",
                    "reason": "; ".join(errors)
                })
                continue

            sale_id, date, customer, city, product, quantity, unit_price = row

            try:
                sale_id = int(sale_id)

                if sale_id <= 0:
                    errors.append("Sale ID must be greater than zero.")

                elif sale_id in processed_sale_ids:
                    errors.append("Duplicate sale ID.")

            except ValueError:
                errors.append("Sale ID must be a valid integer.")

            try:
                datetime.strptime(date, "%Y-%m-%d")
            except ValueError:
                errors.append("Invalid date format. Expected YYYY-MM-DD")

            if not customer.strip():
                errors.append("Customer is required.")

            if not city.strip():
                errors.append("City is required.")

            if not product.strip():
                errors.append("Product is required.")

            try:
                quantity = int(quantity)

            except ValueError:
                errors.append("Quantity must be a valid integer.")

            try:
                unit_price = int(unit_price)

            except ValueError:
                errors.append("Unit price must be a valid integer.")

            if isinstance(quantity, int) and quantity <= 0:
                errors.append("Quantity must be positive.")

            if isinstance(unit_price, int) and unit_price <= 0:
                errors.append("Unit price must be positive.")

            if errors:
                invalid_sales.append({
                    "sale_id": sale_id if isinstance(sale_id, int) else row[0],
                    "date": date,
                    "customer": customer,
                    "city": city,
                    "product": product,
                    "quantity": quantity if isinstance(quantity, int) else row[5],
                    "unit_price": unit_price if isinstance(unit_price, int) else row[6],
                    "reason": "; ".join(errors)
                })
                continue

            total_sale = quantity * unit_price
            total_revenue += total_sale
            processed_sale_ids.add(sale_id)

            processed_sales.append({
                "sale_id": sale_id,
                "date": date,
                "customer": customer,
                "city": city,
                "product": product,
                "quantity": quantity,
                "unit_price": unit_price,
                "total_sale": total_sale
            })

    return processed_sales, invalid_sales, total_revenue


def main():
    """
    Execute the sales ingestion pipeline.
    """
    try:
        processed_sales, invalid_sales, total_revenue = process_sales()

    except FileNotFoundError:
        print("Error: Source file not found.")
        return

    if processed_sales:
        with open(
            "data/processed/sales_processed.csv",
            "w",
            newline="",
            encoding="utf-8"
        ) as file:
            writer = csv.DictWriter(file, fieldnames=processed_sales[0].keys())
            writer.writeheader()
            writer.writerows(processed_sales)

    if invalid_sales:
        with open(
            "data/processed/invalid_sales.csv",
            "w",
            newline="",
            encoding="utf-8"
        ) as file:
            writer = csv.DictWriter(file, fieldnames=invalid_sales[0].keys())
            writer.writeheader()
            writer.writerows(invalid_sales)

    print("Sales ingestion completed.")
    print(f"Processed sales: {len(processed_sales)}")
    print(f"Rejected sales: {len(invalid_sales)}")
    print(f"Total revenue: ${total_revenue:,.2f}")


if __name__ == "__main__":
    main()
