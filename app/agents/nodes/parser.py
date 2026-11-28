import os
import json
from groq import AsyncGroq
from app.schemas.invoice import InvoiceExtraction
from app.agents.state import AgentState

# Groq Vision Model
GROQ_MODEL = "meta-llama/llama-4-scout-17b-16e-instruct"

from app.core.config import settings

client = AsyncGroq(api_key=settings.GROQ_API_KEY)

async def parse_invoice_node(state: AgentState) -> dict:
    """
    Node A: Extract structured invoice JSON using Groq Llama-4-Scout Vision.
    """
    print(f"👁️  Groq Llama 4 Vision: Parsing invoice -> {state['file_name']}")

    try:
        # ---- SYSTEM PROMPT ----
        system_prompt = """
        You are an expert Invoice Extraction AI.
        Your job is to extract structured billing data from invoice images.

        Return STRICT JSON in this exact schema:

        {
          "vendor_name": "string",
          "invoice_date": "YYYY-MM-DD or null",
          "items": [
            {
              "item_name": "string",
              "model_number": "string or null",
              "quantity": number,
              "unit_price": number,
              "total_price": number,
              "currency": "INR"
            }
          ],
          "summary": "string"
        }

        RULES:
        - DO NOT return markdown.
        - DO NOT wrap JSON in ```json.
        - DO NOT add comments.
        - If unsure, return null fields.
        """

        # ---- Build message payload ----
        content_payload = [{"type": "text", "text": "Extract all invoice fields into JSON."}]

        for img in state["image_data"][:5]:  # Groq limit: max 5 images
            content_payload.append({
                "type": "image_url",
                "image_url": {"url": f"data:image/jpeg;base64,{img}"}
            })

        # ---- Call Groq Vision ----
        res = await client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": content_payload},
            ],
            temperature=0,
            max_completion_tokens=4096,
        )

        raw = res.choices[0].message.content

        # ---- Clean JSON ----
        clean = (
            raw.replace("```json", "")
               .replace("```", "")
               .strip()
        )

        data = json.loads(clean)

        # ---- Validate with Pydantic ----
        extraction = InvoiceExtraction(**data)

        return {"extraction": extraction, "error": None}

    except Exception as e:
        print(f"❌ Groq Vision Parsing Error: {e}")
        return {"error": str(e), "extraction": None}
