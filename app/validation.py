from fastapi import APIRouter
from datetime import datetime
from typing import List

router = APIRouter()


@router.post("/validate-pr", response_model=dict)
def validate_pr(body: dict):
    """Validate a procurement request.

    The endpoint accepts a JSON payload representing a procurement request and returns
    a response indicating whether the request passed validation and a list of
    validation errors if any.

    Args:
        body: The body of the request as a plain dictionary.

    Returns:
        A dictionary containing ``success`` (bool) and ``errors`` (list[str]).
    """
    errors: List[str] = []

    # Required fields – these are the core fields that must be present for a
    # procurement request.  ``pydantic`` would normally enforce this, but
    # using a dict allows us to produce a clean, consistent error list.
    required_fields = [
        "request_id",
        "category",
        "request_type",
        "requester_id",
        "budget_amount",
        "funding_type",
    ]
    for field in required_fields:
        if field not in body or body[field] is None or body[field] == "":
            errors.append(f"Missing mandatory field: {field}")

    # Business rule: budget amount limits based on funding type.
    if "budget_amount" in body and "funding_type" in body:
        try:
            amount = float(body["budget_amount"])
        except (TypeError, ValueError):
            errors.append("budget_amount must be a numeric value")
        else:
            funding = str(body["funding_type"]).lower()
            if amount > 10000 and funding != "external":
                errors.append(
                    "Budget amount cannot exceed 10000 for internal funding"
                )

    # If the request is outsourced, a vendor identifier must be supplied.
    if body.get("outsourcing_flag"):
        if not body.get("vendor_id"):
            errors.append("Vendor ID required for outsourcing requests")

    # High‑urgency requests must provide a target end date within 30 days.
    if body.get("urgency_level") and str(body["urgency_level"]).lower() == "high":
        target = body.get("target_end_date")
        if not target:
            errors.append("Target end date required for high urgency requests")
        else:
            try:
                target_dt = datetime.fromisoformat(target)
            except Exception:
                errors.append("Invalid target_end_date format (expect ISO 8601)")
            else:
                now = datetime.utcnow()
                if target_dt < now or (target_dt - now).total_seconds() > 30 * 24 * 3600:
                    errors.append(
                        "High urgency requests must have target end date within 30 days"
                    )

    success = len(errors) == 0
    return {"success": success, "errors": errors}
