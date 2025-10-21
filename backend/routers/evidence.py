# Evidence router
from fastapi import APIRouter
router = APIRouter()

@router.get("/")
async def list_evidence():
    return {"message": "List evidence"}
