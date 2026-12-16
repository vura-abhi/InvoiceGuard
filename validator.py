from decimal import Decimal, InvalidOperation
from datetime import date


def to_number(value):
    try:
        number = Decimal(str(value))
        return number if number.is_finite() else None
    except (InvalidOperation, ValueError, TypeError):
        return None


def validate_invoice(invoice):
    issues = []

    # 1. Check required fields
    required_fields = [
        "vendor_name",
        "invoice_number",
        "invoice_date",
        "due_date",
        "currency",
        "subtotal",
        "tax",
        "total"
    ]

    for field in required_fields:
        value = invoice.get(field)

        if value is None or str(value).strip() == "":
            issues.append(
                f"Missing field: {field.replace('_', ' ')}"
            )

    # 2. Validate invoice dates
    dates = {}

    for field in ["invoice_date", "due_date"]:
        try:
            dates[field] = date.fromisoformat(
                str(invoice.get(field))
            )
        except (ValueError, TypeError):
            issues.append(f"Invalid or missing {field}")

    if len(dates) == 2:
        if dates["due_date"] < dates["invoice_date"]:
            issues.append("Due date is before invoice date.")

    # 3. Validate monetary amounts
    subtotal = to_number(invoice.get("subtotal"))
    tax = to_number(invoice.get("tax"))
    total = to_number(invoice.get("total"))

    tolerance = Decimal("0.01")

    for name, value in [
        ("Subtotal", subtotal),
        ("Tax", tax),
        ("Total", total)
    ]:
        if value is None:
            issues.append(f"{name} is not a valid number.")
        elif value < 0:
            issues.append(f"{name} cannot be negative.")

    if total is not None and total == 0:
        issues.append("Invoice total is zero.")

    if all(v is not None for v in [subtotal, tax, total]):
        expected_total = subtotal + tax

        if abs(expected_total - total) > tolerance:
            issues.append(
                f"Total mismatch: expected {expected_total}, "
                f"but invoice shows {total}."
            )

    # 4. Validate line items
    items = invoice.get("line_items")
    calculated_subtotal = Decimal("0")
    valid_amounts = True

    if not isinstance(items, list) or not items:
        issues.append("No readable line items found.")
    else:
        for index, item in enumerate(items, start=1):

            if not isinstance(item, dict):
                issues.append(f"Invalid line item {index}.")
                valid_amounts = False
                continue

            quantity = to_number(item.get("quantity"))
            price = to_number(item.get("unit_price"))
            amount = to_number(item.get("amount"))

            if not item.get("description"):
                issues.append(
                    f"Item {index}: missing description."
                )

            if any(v is None for v in [quantity, price, amount]):
                issues.append(
                    f"Item {index}: missing or invalid values."
                )
                valid_amounts = False
                continue

            if quantity <= 0 or price < 0 or amount < 0:
                issues.append(
                    f"Item {index}: invalid quantity or price."
                )

            if abs(quantity * price - amount) > tolerance:
                issues.append(
                    f"Item {index}: amount calculation mismatch."
                )

            calculated_subtotal += amount

        if valid_amounts and subtotal is not None:
            if abs(calculated_subtotal - subtotal) > tolerance:
                issues.append(
                    "Line item amounts do not match subtotal."
                )

    # 5. Include AI extraction warnings
    warnings = invoice.get("extraction_warnings", [])

    if isinstance(warnings, list):
        for warning in warnings:
            issues.append(f"AI warning: {warning}")
    else:
        issues.append("Invalid AI warnings format.")

    # 6. Return recommendation
    return {
        "status": (
            "Needs Human Review"
            if issues
            else "Ready for Clerk Approval"
        ),
        "issues": issues
    }