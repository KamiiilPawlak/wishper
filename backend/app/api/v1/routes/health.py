from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/health", summary="Health check", description="Liveness probe for the API service.")
def health() -> dict[str, str]:
    return {"status": "ok"}
