from fastapi import APIRouter

from app.schemas.sistem import SaglikYaniti

router = APIRouter(prefix="/sistem", tags=["sistem"])


@router.get("/saglik")
def saglik() -> SaglikYaniti:
    return SaglikYaniti()
