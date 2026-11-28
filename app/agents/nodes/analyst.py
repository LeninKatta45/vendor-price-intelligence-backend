# app/agents/nodes/analyst.py
import os
import json
import logging
from typing import Any, List, Dict

from groq import AsyncGroq
from app.agents.state import AgentState
from app.schemas.invoice import NegotiationStrategy, LineItemVerdict
from app.core.config import settings

logger = logging.getLogger("analyst")
logger.setLevel(logging.DEBUG)
if not logger.handlers:
    ch = logging.StreamHandler()
    ch.setLevel(logging.DEBUG)
    logger.addHandler(ch)

# Use the Groq production model
GROQ_MODEL = "llama-3.3-70b-versatile"

# Create a single AsyncGroq client instance (re-use across calls)
# Using settings.GROQ_API_KEY to ensure it is loaded correctly
client = AsyncGroq(api_key=settings.GROQ_API_KEY)

def _safe_extract_message_content(choice: Any) -> str:
    """
    Robustly extract textual content from various Groq SDK response shapes.
    """
    try:
        # typical: choice.message.content (string) or choice.message (object)
        # try attribute access
        if hasattr(choice, "message"):
            msg = getattr(choice, "message")
            # message may be dict-like or object with 'content'
            if isinstance(msg, dict):
                content = msg.get("content") or msg.get("text") or ""
            else:
                content = getattr(msg, "content", None) or getattr(msg, "text", None) or str(msg)
        elif isinstance(choice, dict):
            # dict-like fallback
            content = choice.get("message", "") or choice.get("text", "") or choice.get("content", "")
        else:
            content = str(choice)
        # if it's a list of parts, join
        if isinstance(content, list):
            parts = []
            for p in content:
                if isinstance(p, dict):
                    parts.append(p.get("text", "") or p.get("content", "") or "")
                else:
                    parts.append(str(p))
            content = "".join(parts)
        return str(content).strip()
    except Exception as e:
        logger.exception("Failed extracting message content: %s", e)
        return str(choice)

def _clean_json_candidate(raw: str) -> str:
    """
    Try to isolate the JSON part of a model response if the model
    returned extra text. Return the substring starting at first '{' or '['.
    """
    if not raw:
        return raw
    s = raw.strip()
    s = s.replace("```json", "").replace("```", "").strip()
    # find first JSON opening bracket
    idx = None
    for ch in ("{", "["):
        i = s.find(ch)
        if i != -1 and (idx is None or i < idx):
            idx = i
    if idx is not None and idx > 0:
        s = s[idx:]
    return s

async def analyst_node(state: AgentState) -> dict:
    """
    Node C: Analyst Node
    Inputs (via state):
      - state['extraction'] : invoice extraction (pydantic model)
      - state['market_data'] : list/dict with market pricing info
    Outputs:
      - {"strategy": NegotiationStrategy(...)} on success
      - {"error": "msg"} on failure
    """
    logger.info("🧠 Agent: Starting analysis...")

    extraction = state.get("extraction")
    market_data = state.get("market_data")

    if not extraction or not market_data:
        return {"error": "Missing extraction or market_data in state."}

    # --- 1. Logic layer: compute per-line verdicts (deterministic) ---
    verdicts: List[LineItemVerdict] = []
    total_savings = 0.0

    # Build market lookup: item_name -> {price: float, links: list}
    market_map: Dict[str, Dict[str, Any]] = {}
    # market_data expected to be list/dict of objects with item_name and found_price_low
    # Accept both dicts and objects
    for m in market_data:
        try:
            name = getattr(m, "item_name", None) or (m.get("item_name") if isinstance(m, dict) else None)
            price = getattr(m, "found_price_low", None) or (m.get("found_price_low") if isinstance(m, dict) else None)
            links = getattr(m, "source_links", []) or (m.get("source_links") if isinstance(m, dict) else [])
            if name and price:
                market_map[name] = {"price": float(price), "links": links}
        except Exception:
            continue

    for item in extraction.items:
        item_name = item.item_name
        vendor_price = float(item.unit_price)
        qty = float(item.quantity or 1)
        market_info = market_map.get(item_name, {})
        market_price = float(market_info.get("price", 0.0))
        source_links = market_info.get("links", [])

        status = "Unknown"
        reason = "No market data found."
        savings = 0.0

        if market_price > 0:
            diff = vendor_price - market_price
            if diff > 0:
                savings = diff * qty
                total_savings += savings
                if vendor_price > market_price * 1.10:
                    status = "Overpaying"
                    reason = f"Vendor price ₹{vendor_price} vs market ₹{market_price}"
                else:
                    status = "Slightly High"
                    reason = f"Vendor price slightly above market (₹{vendor_price} vs ₹{market_price})"
            else:
                status = "Good"
                reason = "Vendor price at or below market"
        verdict = LineItemVerdict(
            item_name=item_name,
            vendor_price=vendor_price,
            market_price=market_price,
            savings_potential=round(savings, 2),
            status=status,

            reasoning=reason,
            source_links=source_links
        )
        verdicts.append(verdict)

    # --- 2. Persuasion layer: generate an email if savings exist ---
    email_body = "No negotiation required; vendor prices are competitive."

    if total_savings > 0:
        # Build a compact structured payload (JSON) for the LLM
        bad_items = [
            {
                "item_name": v.item_name,
                "vendor_price": v.vendor_price,
                "market_price": v.market_price,
                "savings_potential": v.savings_potential,
                "reasoning": v.reasoning
            }
            for v in verdicts if v.status in ("Overpaying",)
        ]

        # Compose a strict prompt requesting ONLY the email body (no subject or signatures)
        system_instructions = (
            "You are a professional senior procurement manager. "
            "Given the context and discrepancies, generate a single, professional, firm-but-polite email body "
            "to the supplier requesting a credit or price match. "
            "RETURN ONLY THE EMAIL BODY as plain text (no subject line, no salutations placeholders or signatures)."
        )

        user_payload = {
            "context": {
                "vendor_name": extraction.vendor_name,
                "invoice_date": extraction.invoice_date or "Recent",
                "total_overpayment_inr": round(total_savings, 2),
            },
            "issues": bad_items,
            "instructions": [
                "Tone: professional, polite, firm.",
                "Provide data-backed points referencing item names and amounts.",
                "Request either a credit note for this invoice or a price match for future orders."
            ]
        }

        # Assemble messages in Groq chat format (system + user)
        messages = [
            {"role": "system", "content": system_instructions},
            {"role": "user", "content": json.dumps(user_payload)}
        ]

        # Call Groq chat completions (async)
        try:
            response = await client.chat.completions.create(
                model=GROQ_MODEL,
                messages=messages,
                temperature=0.3,
                max_completion_tokens=800
            )

            # Extract text robustly
            # response.choices[0].message.content is typical; be defensive
            choice0 = None
            try:
                choice0 = response.choices[0]
            except Exception:
                # try dict-like access
                choice0 = response["choices"][0] if isinstance(response, dict) else None

            raw = _safe_extract_message_content(choice0)
            email_body = raw.strip()

            # As a safety, remove any leading/trailing non-email commentary
            # if the model accidentally returned JSON or fences, strip them
            if email_body.startswith("```"):
                email_body = email_body.strip("`")
            # If the model returned JSON accidentally, try to find plain text part
            if email_body.strip().startswith("{") or email_body.strip().startswith("["):
                # attempt to locate a "email_body" field in JSON
                try:
                    parsed = json.loads(_clean_json_candidate(email_body))
                    email_body = parsed.get("email_body") or parsed.get("body") or json.dumps(parsed)
                except Exception:
                    # fallback: keep raw
                    pass

        except Exception as e:
            logger.exception("AI Email Gen Failed: %s", e)
            # keep deterministic fallback text but also report error
            email_body = (
                "Error generating automated email. Please draft manually using the supplied savings report."
            )

    # Build strategy object
    strategy = NegotiationStrategy(
        verdicts=verdicts,
        total_savings=round(total_savings, 2),
        email_draft=email_body
    )

    logger.info("🧠 Analyst finished: total_savings=%s", strategy.total_savings)
    return {"strategy": strategy}
