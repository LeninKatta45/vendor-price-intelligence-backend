# QuoteScanner AI Backend (Final MVP Phase 1)

This is the Final, Verified, Production-Ready Backend for QuoteScanner AI.

## Features
- **Invoice Extraction**: Uses Groq Llama-4-Scout Vision to extract structured data from PDF invoices.
- **Market Research**: Uses Google Serper API to find market prices for extracted items in parallel.
- **Truth Gap Analysis**: Compares invoice prices with market prices.
- **Negotiation Strategy**: Generates a professional negotiation email using LLaMA 3 70B via LiteLLM.
- **Production Ready**: Includes strict typing, error handling, and async execution.

## Setup

1.  **Prerequisites**:
    -   Python 3.10+
    -   Poppler (for PDF processing). Ensure `pdftoppm` is in your PATH.
        -   Windows: Download from [github.com/oschwartz10612/poppler-windows](https://github.com/oschwartz10612/poppler-windows/releases/), extract, and add `bin` to PATH.

2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Environment Variables**:
    Create a `.env` file in the root directory:
    ```env
    GROQ_API_KEY=your_groq_key
    SERPER_API_KEY=your_serper_key
    ```

4.  **Run Server**:
    ```bash
    uvicorn app.main:app --reload
    ```

## API Usage

### Analyze Invoice
- **Endpoint**: `POST /api/v1/analysis/upload`
- **Body**: `multipart/form-data` with `file` (PDF).
- **Response**:
    ```json
    {
        "filename": "invoice.pdf",
        "extraction": { ... },
        "market_data": [ ... ],
        "strategy": {
            "verdicts": [ ... ],
            "total_savings": 12500.00,
            "email_draft": "Dear Vendor..."
        }
    }
    ```
