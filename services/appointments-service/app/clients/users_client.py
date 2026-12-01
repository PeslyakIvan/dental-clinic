import httpx
from fastapi import HTTPException

from ..config import settings


async def _get(path: str, token: str) -> dict:
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            r = await client.get(
                f"{settings.users_service_url}{path}",
                headers={"Authorization": f"Bearer {token}"},
            )
    except httpx.RequestError:
        raise HTTPException(status_code=503, detail="Users service unavailable")
    if r.status_code == 404:
        raise HTTPException(status_code=404, detail=f"Resource not found: {path}")
    if r.status_code >= 400:
        raise HTTPException(status_code=502, detail=f"Users service error: {r.text}")
    return r.json()


async def get_doctor(doctor_id: int, token: str) -> dict:
    return await _get(f"/doctors/{doctor_id}", token)


async def get_patient(patient_id: int, token: str) -> dict:
    return await _get(f"/patients/{patient_id}", token)
