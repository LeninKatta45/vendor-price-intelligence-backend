import asyncio
import aiohttp
import json
from app.agents.state import AgentState
from app.schemas.invoice import MarketDataResponse
from app.core.config import settings

SERPER_URL = "https://google.serper.dev/shopping"

async def _fetch_single_item_price(session, item) -> MarketDataResponse:
    """
    Searches Google Shopping for a single item.
    """
    # 1. Build Query: "[Name] [Model] price India"
    query = f"{item.item_name} {item.model_number or ''} price India"
    query = " ".join(query.split()) # Clean spaces

    payload = json.dumps({
        "q": query,
        "location": "India",
        "gl": "in",
        "num": 5
    })

    headers = {
        'X-API-KEY': settings.SERPER_API_KEY,
        'Content-Type': 'application/json'
    }

    try:
        async with session.post(SERPER_URL, headers=headers, data=payload) as response:
            if response.status != 200:
                return MarketDataResponse(
                    item_name=item.item_name, search_query=query, found_price_low=0, found_price_high=0, currency="INR", source_links=[], notes="API Error"
                )

            data = await response.json()
            shopping_results = data.get("shopping", [])

            prices = []
            links = []

            for res in shopping_results:
                if "price" in res:
                    # Clean price string (e.g. "₹1,200" -> 1200.0)
                    p_str = str(res["price"]).replace("₹", "").replace(",", "").replace("INR", "").strip()
                    try:
                        p_val = float(p_str)
                        prices.append(p_val)
                        links.append(res.get("link", ""))
                    except:
                        continue
            
            if not prices:
                return MarketDataResponse(
                    item_name=item.item_name, search_query=query, found_price_low=0, found_price_high=0, currency="INR", source_links=[], notes="No prices found"
                )

            return MarketDataResponse(
                item_name=item.item_name,
                search_query=query,
                found_price_low=min(prices),
                found_price_high=max(prices),
                currency="INR",
                source_links=links[:3],
                notes=f"Found {len(prices)} sellers"
            )

    except Exception as e:
        return MarketDataResponse(
            item_name=item.item_name, search_query=query, found_price_low=0, found_price_high=0, currency="INR", source_links=[], notes=f"Error: {str(e)}"
        )


async def market_research_node(state: AgentState) -> dict:
    """
    Node B: Takes extracted items -> Parallel Search -> Returns Market Data
    """
    print("🌍 Agent: Starting Market Research...")
    
    if not state.get("extraction") or not state["extraction"].items:
        print("⚠️ No items to research.")
        return {"market_data": []}

    items = state["extraction"].items
    results = []

    # Efficient: Reuse one SSL session for all requests
    async with aiohttp.ClientSession() as session:
        tasks = [ _fetch_single_item_price(session, item) for item in items ]
        results = await asyncio.gather(*tasks)

    print(f"✅ Research Complete. Processed {len(results)} items.")
    return {"market_data": results}
