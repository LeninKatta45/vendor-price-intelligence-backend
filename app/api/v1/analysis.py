from fastapi import APIRouter, UploadFile, File, HTTPException
from app.services.pdf_utils import pdf_to_base64_images
from app.agents.graph import agent_app
from app.schemas.invoice import AnalysisResponse

router = APIRouter()

@router.post("/upload", response_model=AnalysisResponse)
async def analyze_invoice(file: UploadFile = File(...)):
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="File must be a PDF")
    
    print(f"🚀 Processing: {file.filename}")
    content = await file.read()
    print(f"📂 File read complete. Size: {len(content)} bytes")
    
    # 1. Image Conversion
    try:
        print("🖼️ Starting PDF to Image conversion...")
        images = await pdf_to_base64_images(content)
        print(f"🖼️ Conversion complete. {len(images)} images generated.")
    except Exception as e:
        print(f"❌ PDF Error: {e}")
        raise HTTPException(status_code=500, detail=f"PDF Error: {str(e)}")

    # 2. Run Graph
    print("🤖 Initializing Agent Graph...")
    initial_state = {
        "file_name": file.filename,
        "image_data": images,
        "extraction": None,
        "market_data": None,
        "strategy": None,
        "error": None
    }
    
    print("🏃 Invoking Agent Graph...")
    final_state = await agent_app.ainvoke(initial_state)
    print("🏁 Agent Graph execution complete.")
    
    if final_state.get("error"):
        raise HTTPException(status_code=500, detail=f"AI Error: {final_state['error']}")

    # 3. Return Full Analysis
    return AnalysisResponse(
        filename=file.filename,
        extraction=final_state['extraction'],
        market_data=final_state.get('market_data'),
        strategy=final_state.get('strategy')
    )
