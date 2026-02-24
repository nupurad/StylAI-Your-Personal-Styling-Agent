from fastapi import APIRouter, File, UploadFile

from app.services.storage import StorageService

router = APIRouter(tags=["upload"])
storage = StorageService()


@router.post("/upload")
async def upload_image(file: UploadFile = File(...)) -> dict[str, str]:
    image_url = await storage.save_temp_image(file)
    return {"image_url": image_url}
