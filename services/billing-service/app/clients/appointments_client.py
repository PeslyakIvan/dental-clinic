import httpx
from fastapi import HTTPException

from ..config import settings


async def get_appointment(appointment_id: int, token: str) -> dict:
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            r = await client.get(
                f"{settings.appointments_service_url}/appointments/{appointment_id}",
                headers={"Authorization": f"Bearer {token}"},
            )
    except httpx.RequestError:
        raise HTTPException(status_code=503, detail="Appointments service unavailable")
    if r.status_code == 404:
        raise HTTPException(status_code=404, detail="Appointment not found")
    if r.status_code >= 400:
        raise HTTPException(status_code=502, detail="Appointments service error")
    return r.json()
