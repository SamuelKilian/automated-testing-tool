from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Response, status
from sqlalchemy.orm import Session

from src.incident_api.database import get_db
from src.incident_api.schemas import IncidentCreate, IncidentRead, IncidentUpdate
from src.incident_api.services import IncidentService

app = FastAPI()


def get_incident_service(
    db: Annotated[Session, Depends(get_db)],
) -> IncidentService:
    return IncidentService(db)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "healthy"}


@app.post(
    "/incidents",
    response_model=IncidentRead,
    status_code=status.HTTP_201_CREATED,
)
def create_incident(
    incident: IncidentCreate,
    service: Annotated[IncidentService, Depends(get_incident_service)],
) -> IncidentRead:
    return service.create_incident(incident)


@app.get("/incidents", response_model=list[IncidentRead])
def get_all_incidents(
    service: Annotated[IncidentService, Depends(get_incident_service)],
) -> list[IncidentRead]:
    return service.get_all_incidents()


@app.get("/incidents/{incident_id}", response_model=IncidentRead)
def get_incident(
    incident_id: int,
    service: Annotated[IncidentService, Depends(get_incident_service)],
) -> IncidentRead:
    incident = service.get_incident(incident_id)
    if incident is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Incident not found.",
        )
    return incident


@app.patch("/incidents/{incident_id}", response_model=IncidentRead)
def update_incident(
    incident_id: int,
    updates: IncidentUpdate,
    service: Annotated[IncidentService, Depends(get_incident_service)],
) -> IncidentRead:
    incident = service.update_incident(incident_id, updates)
    if incident is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Incident not found.",
        )
    return incident


@app.delete(
    "/incidents/{incident_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
)
def delete_incident(
    incident_id: int,
    service: Annotated[IncidentService, Depends(get_incident_service)],
) -> Response:
    if not service.delete_incident(incident_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Incident not found.",
        )
    return Response(status_code=status.HTTP_204_NO_CONTENT)
