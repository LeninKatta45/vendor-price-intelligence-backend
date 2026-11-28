import base64
import io
import asyncio
from concurrent.futures import ThreadPoolExecutor
from pdf2image import convert_from_bytes

# Thread pool for CPU-bound image processing
executor = ThreadPoolExecutor(max_workers=4)

def _convert_pdf_sync(pdf_bytes: bytes) -> list[str]:
    """Sync function to be run in a thread."""
    try:
        # Limit to first 3 pages for MVP to save tokens/cost
        images = convert_from_bytes(pdf_bytes, first_page=1, last_page=3)
        base64_images = []
        
        for img in images:
            # Resize optimization: Max 2000px dimension
            if img.width > 2000 or img.height > 2000:
                img.thumbnail((2000, 2000))
            
            buffered = io.BytesIO()
            # Convert to JPEG (Lighter than PNG for LLMs)
            img.save(buffered, format="JPEG", quality=85) 
            img_str = base64.b64encode(buffered.getvalue()).decode("utf-8")
            base64_images.append(img_str)
            
        return base64_images
    except Exception as e:
        print(f"PDF Conversion Error: {e}")
        raise ValueError("Failed to process PDF. Ensure 'poppler' is installed on server.")

async def pdf_to_base64_images(pdf_bytes: bytes) -> list[str]:
    """Async wrapper that prevents blocking the event loop."""
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(executor, _convert_pdf_sync, pdf_bytes)
