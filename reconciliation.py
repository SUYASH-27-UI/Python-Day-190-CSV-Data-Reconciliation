
import csv
from decimal import Decimal, InvalidOperation

ORDERS_FILE = "orders.csv"
PAYMENTS_FILE = "payments.csv"
REPORT_FILE = "reconciliation_report.csv"


def load_records(filename):
    records = {}

    with open(filename, "r", newline="") as file:
        reader = csv.DictReader(file)

        if not {"order_id", "amount"}.issubset(reader.fieldnames or []):
            raise ValueError(f"Invalid columns in {filename}")

        for row in reader:
            order_id = row["order_id"].strip()

            if not order_id:
                raise ValueError(f"Missing order ID in {filename}")

            if order_id in records:
                raise ValueError(
                    f"Duplicate order ID {order_id} in {filename}"
                )

            amount = Decimal(row["amount"])

            if not amount.is_finite() or amount < 0:
                raise ValueError(f"Invalid amount for {order_id}")

            records[order_id] = amount

    return records


def reconcile():
    orders = load_records(ORDERS_FILE)
    payments = load_records(PAYMENTS_FILE)

    all_ids = sorted(set(orders) | set(payments))

    report = []
    counts = {
        "MATCHED": 0,
        "AMOUNT_MISMATCH": 0,
        "PAYMENT_MISSING": 0,
        "ORDER_MISSING": 0
    }

    for order_id in all_ids:
        order_amount = orders.get(order_id)
        payment_amount = payments.get(order_id)

        if order_amount is None:
            status = "ORDER_MISSING"
        elif payment_amount is None:
            status = "PAYMENT_MISSING"
        elif order_amount == payment_amount:
            status = "MATCHED"
        else:
            status = "AMOUNT_MISMATCH"

        counts[status] += 1

        report.append([
            order_id,
            str(order_amount) if order_amount is not None else "",
            str(payment_amount) if payment_amount is not None else "",
            status
        ])

    with open(REPORT_FILE, "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow([
            "Order ID", "Order Amount", "Payment Amount", "Status"
        ])
        writer.writerows(report)

    print("\n===== RECONCILIATION REPORT =====")
    print("Total Orders       :", len(orders))
    print("Total Payments     :", len(payments))
    print("Matched            :", counts["MATCHED"])
    print("Amount Mismatches  :", counts["AMOUNT_MISMATCH"])
    print("Payment Missing    :", counts["PAYMENT_MISSING"])
    print("Order Missing      :", counts["ORDER_MISSING"])
    print("\nReport saved:", REPORT_FILE)


if __name__ == "__main__":
    try:
        reconcile()
    except (FileNotFoundError, ValueError, InvalidOperation) as error:
        print("Error:", error)
