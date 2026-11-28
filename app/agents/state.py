from typing import TypedDict, List, Optional
from app.schemas.invoice import InvoiceExtraction, MarketDataResponse, NegotiationStrategy

class AgentState(TypedDict):
    # Inputs
    file_name: str
    image_data: List[str]
    
    # Node Outputs
    extraction: Optional[InvoiceExtraction]
    market_data: Optional[List[MarketDataResponse]]
    strategy: Optional[NegotiationStrategy] # <--- The Final Output
    
    # System
    error: Optional[str]
