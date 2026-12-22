import pytest
import csv
from src.ingest_sales import process_sales


@pytest.fixture
def sales_headers():
    return [
        "sale_id",
        "date",
        "customer",
        "city",
        "product",
        "quantity",
        "unit_price"
    ]


@pytest.fixture
def sales_file(tmp_path, sales_headers):

    def create_sales_file(quantity=5, price=2500, duplicate=False, date="2026-12-01", customer="Carlos", city="Bogota", product="Arroz", sale_id=1, quantity_second=3):
        input_file = tmp_path / "sales.csv"

        with open(input_file, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)

            writer.writerow(sales_headers)

            writer.writerow([
                sale_id,
                date,
                customer,
                city,
                product,
                quantity,
                price
            ])

            if duplicate:
                writer.writerow([
                    1,
                    "2026-12-02",
                    "Ana",
                    "Medellin",
                    "Leche",
                    quantity_second,
                    4200
                ])

        return input_file

    return create_sales_file


@pytest.mark.parametrize("price, expected_valid", [
    (-2500, False),
    (0, False),
    (1, True)
])
def test_unit_price_validation(price, expected_valid, sales_file):
    input_file = sales_file(price=price)

    processed_sales, invalid_sales, total_revenue = process_sales(input_file)

    assert len(processed_sales) == int(expected_valid)
    assert len(invalid_sales) == int(not expected_valid)
    assert total_revenue == (5 * price if expected_valid else 0)


def test_process_valid_sale(sales_file):
    input_file = sales_file()

    processed_sales, invalid_sales, total_revenue = process_sales(input_file)

    assert len(processed_sales) == 1
    assert len(invalid_sales) == 0
    assert total_revenue == 12500


def test_reject_negative_quantity(sales_file):
    input_file = sales_file(quantity=-5)

    processed_sales, invalid_sales, total_revenue = process_sales(input_file)

    assert len(processed_sales) == 0
    assert len(invalid_sales) == 1
    assert total_revenue == 0


def test_reject_duplicate_sale_id(sales_file):
    input_file = sales_file(duplicate=True)

    processed_sales, invalid_sales, total_revenue = process_sales(input_file)

    assert len(processed_sales) == 1
    assert len(invalid_sales) == 1
    assert total_revenue == 12500
    assert invalid_sales[0]["reason"] == "Duplicate sale ID."


def test_reject_invalid_date(sales_file):
    input_file = sales_file(date="2026-13-40")

    processed_sales, invalid_sales, total_revenue = process_sales(input_file)

    assert len(processed_sales) == 0
    assert len(invalid_sales) == 1
    assert total_revenue == 0
    assert invalid_sales[0]["reason"] == "Invalid date format. Expected YYYY-MM-DD"


def test_reject_missing_customer(sales_file):
    input_file = sales_file(customer="")

    processed_sales, invalid_sales, total_revenue = process_sales(input_file)

    assert len(processed_sales) == 0
    assert len(invalid_sales) == 1
    assert total_revenue == 0
    assert invalid_sales[0]["reason"] == "Customer is required."


def test_reject_customer_with_whitespace(sales_file):
    input_file = sales_file(customer="   ")

    processed_sales, invalid_sales, total_revenue = process_sales(input_file)

    assert len(processed_sales) == 0
    assert len(invalid_sales) == 1
    assert total_revenue == 0
    assert invalid_sales[0]["reason"] == "Customer is required."


def test_reject_missing_city(sales_file):
    input_file = sales_file(city="")

    processed_sales, invalid_sales, total_revenue = process_sales(input_file)

    assert len(processed_sales) == 0
    assert len(invalid_sales) == 1
    assert total_revenue == 0
    assert invalid_sales[0]["reason"] == "City is required."


def test_reject_city_with_whitespace(sales_file):
    input_file = sales_file(city="   ")

    processed_sales, invalid_sales, total_revenue = process_sales(input_file)

    assert len(processed_sales) == 0
    assert len(invalid_sales) == 1
    assert total_revenue == 0
    assert invalid_sales[0]["reason"] == "City is required."


def test_reject_missing_product(sales_file):
    input_file = sales_file(product="")

    processed_sales, invalid_sales, total_revenue = process_sales(input_file)

    assert len(processed_sales) == 0
    assert len(invalid_sales) == 1
    assert total_revenue == 0
    assert invalid_sales[0]["reason"] == "Product is required."


def test_reject_product_with_whitespace(sales_file):
    input_file = sales_file(product="   ")

    processed_sales, invalid_sales, total_revenue = process_sales(input_file)

    assert len(processed_sales) == 0
    assert len(invalid_sales) == 1
    assert total_revenue == 0
    assert invalid_sales[0]["reason"] == "Product is required."


def test_reject_non_numeric_sale_id(sales_file):
    input_file = sales_file(sale_id="ABC")

    processed_sales, invalid_sales, total_revenue = process_sales(input_file)

    assert len(processed_sales) == 0
    assert len(invalid_sales) == 1
    assert total_revenue == 0
    assert invalid_sales[0]["reason"] == "Sale ID must be a valid integer."


@pytest.mark.parametrize("sale_id", [
    0,
    -1
])
def test_reject_non_positive_sale_id(sale_id, sales_file):

    input_file = sales_file(sale_id=sale_id)

    processed_sales, invalid_sales, total_revenue = process_sales(input_file)

    assert len(processed_sales) == 0
    assert len(invalid_sales) == 1
    assert total_revenue == 0
    assert invalid_sales[0]["reason"] == "Sale ID must be greater than zero."


def test_reuse_sale_id_after_invalid_record(sales_file):
    input_file = sales_file(quantity=-3, duplicate=True, quantity_second=4)

    processed_sales, invalid_sales, total_revenue = process_sales(input_file)

    assert len(processed_sales) == 1
    assert len(invalid_sales) == 1
    assert total_revenue == 16800
    assert processed_sales[0]["sale_id"] == 1


def test_reject_decimal_quantity(sales_file):
    input_file = sales_file(quantity=2.5)

    processed_sales, invalid_sales, total_revenue = process_sales(input_file)

    assert len(processed_sales) == 0
    assert len(invalid_sales) == 1
    assert total_revenue == 0
    assert invalid_sales[0]["reason"] == "Quantity must be a valid integer."


def test_reject_non_numeric_quantity(sales_file):
    input_file = sales_file(quantity="ABC")

    processed_sales, invalid_sales, total_revenue = process_sales(input_file)

    assert len(processed_sales) == 0
    assert len(invalid_sales) == 1
    assert total_revenue == 0
    assert invalid_sales[0]["reason"] == "Quantity must be a valid integer."


def test_reject_decimal_unit_price(sales_file):
    input_file = sales_file(price=2500.5)

    processed_sales, invalid_sales, total_revenue = process_sales(input_file)

    assert len(processed_sales) == 0
    assert len(invalid_sales) == 1
    assert total_revenue == 0
    assert invalid_sales[0]["reason"] == "Unit price must be a valid integer."


def test_reject_non_numeric_unit_price(sales_file):
    input_file = sales_file(price="ABC")

    processed_sales, invalid_sales, total_revenue = process_sales(input_file)

    assert len(processed_sales) == 0
    assert len(invalid_sales) == 1
    assert total_revenue == 0
    assert invalid_sales[0]["reason"] == "Unit price must be a valid integer."


@pytest.mark.parametrize("date", [
    "2026-02-30",
    "2026-13-10",
    "2026-04-31"
])
def test_reject_nonexistent_dates(date, sales_file):
    input_file = sales_file(date=date)

    processed_sales, invalid_sales, total_revenue = process_sales(input_file)

    assert len(processed_sales) == 0
    assert len(invalid_sales) == 1
    assert total_revenue == 0
    assert invalid_sales[0]["reason"] == "Invalid date format. Expected YYYY-MM-DD"


def test_reject_missing_date(sales_file):
    input_file = sales_file(date="")

    processed_sales, invalid_sales, total_revenue = process_sales(input_file)

    assert len(processed_sales) == 0
    assert len(invalid_sales) == 1
    assert total_revenue == 0
    assert invalid_sales[0]["reason"] == "Invalid date format. Expected YYYY-MM-DD"


def test_reject_date_with_whitespace(sales_file):
    input_file = sales_file(date="   ")

    processed_sales, invalid_sales, total_revenue = process_sales(input_file)

    assert len(processed_sales) == 0
    assert len(invalid_sales) == 1
    assert total_revenue == 0
    assert invalid_sales[0]["reason"] == "Invalid date format. Expected YYYY-MM-DD"


def test_reject_incomplete_row(tmp_path, sales_headers):
    input_file = tmp_path / "sales.csv"

    with open(input_file, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(sales_headers)
        writer.writerow([1, "2026-12-01", "Carlos", "Bogota"])

    processed_sales, invalid_sales, total_revenue = process_sales(input_file)

    assert len(processed_sales) == 0
    assert len(invalid_sales) == 1
    assert total_revenue == 0
    assert invalid_sales[0]["reason"] == "Row incomplete."


def test_reject_row_with_extra_columns(tmp_path, sales_headers):
    input_file = tmp_path / "sales.csv"

    with open(input_file, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(sales_headers)
        writer.writerow([1, "2026-12-01", "Carlos", "Bogota",
                         "Arroz", 5, 2500, "EXTRA"])

    processed_sales, invalid_sales, total_revenue = process_sales(input_file)

    assert len(processed_sales) == 0
    assert len(invalid_sales) == 1
    assert total_revenue == 0
    assert invalid_sales[0]["reason"] == "Row contains extra columns."


def test_handle_empty_csv(tmp_path):
    input_file = tmp_path / "sales.csv"
    input_file.write_text("", encoding="utf-8")

    processed_sales, invalid_sales, total_revenue = process_sales(input_file)

    assert processed_sales == []
    assert invalid_sales == []
    assert total_revenue == 0


def test_handle_csv_with_header_only(tmp_path, sales_headers):
    input_file = tmp_path / "sales.csv"

    with open(input_file, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(sales_headers)

    processed_sales, invalid_sales, total_revenue = process_sales(input_file)

    assert processed_sales == []
    assert invalid_sales == []
    assert total_revenue == 0


def test_handle_missing_file(tmp_path):
    input_file = tmp_path / "nonexistent.csv"

    with pytest.raises(FileNotFoundError):
        process_sales(input_file)