from pydantic import BaseModel, Field
from typing import List, Optional

# --- PART 1: INVOICE EXTRACTION ---
class InvoiceItem(BaseModel):
    item_name: str = Field(..., description="The clear name of the product.")
    model_number: Optional[str] = Field(None, description="Model or SKU.")
    quantity: float = Field(..., description="Quantity extracted.")
    unit_price: float = Field(..., description="Price per unit.")
    total_price: float = Field(..., description="Total line price.")
    currency: str = Field("INR", description="Currency code.")

class InvoiceExtraction(BaseModel):
    vendor_name: str = Field(..., description="Name of the supplier.")
    invoice_date: Optional[str] = Field(None, description="Date of invoice.")
    items: List[InvoiceItem] = Field(..., description="List of line items.")
    summary: str = Field(..., description="Brief summary.")

# --- PART 2: MARKET DATA ---
class MarketDataResponse(BaseModel):
    item_name: str
    search_query: str
    found_price_low: float
    found_price_high: float
    currency: str
    source_links: List[str]
    notes: str

# --- PART 3: ANALYSIS & STRATEGY (NEW) ---
class LineItemVerdict(BaseModel):
    item_name: str
    vendor_price: float
    market_price: float
    savings_potential: float
    status: str  # "Overpaying" | "Fair" | "Great Deal" | "Unknown"
    reasoning: str
    source_links: Optional[List[str]] = None

class NegotiationStrategy(BaseModel):
    verdicts: List[LineItemVerdict]
    total_savings: float
    email_draft: str  # The Killer Feature

# --- PART 4: FINAL API RESPONSE ---
class AnalysisResponse(BaseModel):
    filename: str
    extraction: InvoiceExtraction
    market_data: Optional[List[MarketDataResponse]] = None
    strategy: Optional[NegotiationStrategy] = None
