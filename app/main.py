from fastapi import FastAPI, Body
from pydantic import BaseModel
from typing import List

app = FastAPI(title="Procurement System")

# Dummy vendor data
class Vendor(BaseModel):
    vendor_id: str
    company_name: str
    registration_number: str
    match_status: str

# Sample vendors
VENDORS = [
    Vendor(vendor_id="V001", company_name="Acme Corp", registration_number="12345", match_status="exact"),
    Vendor(vendor_id="V002", company_name="Acme Solutions", registration_number="67890", match_status="partial"),
    Vendor(vendor_id="V003", company_name="Beta Industries", registration_number="54321", match_status="exact"),
]

@app.get("/health")
def health() -> dict:
    return {"status": "ok"}

class VendorSearchRequest(BaseModel):
    query: str

class VendorMatchResponse(BaseModel):
    matches: List[Vendor]

@app.post("/mock/vendor-search", response_model=VendorMatchResponse)
def vendor_search(request: VendorSearchRequest) -> VendorMatchResponse:
    """Simple mock vendor search endpoint.

    Search is case-insensitive and matches vendors whose company_name
    contains the query string or whose registration_number matches exactly
    the query. Returns a list of matching Vendor objects.
    """
    query_lc = request.query.lower()
    matched = [v for v in VENDORS if query_lc in v.company_name.lower() or v.registration_number == request.query]
    return VendorMatchResponse(matches=matched)
