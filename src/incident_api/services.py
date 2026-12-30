from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.incident_api.schemas import (
    IncidentCreate,
    IncidentRead,
    IncidentStatus,
    IncidentUpdate,
)
from src.incident_api.models import Incident


class IncidentService:
    """Create and manage incidents using a database session."""

    def __init__(self, db: Session) -> None:
        self._db = db

    def create_incident(self, incident: IncidentCreate) -> IncidentRead:
        now = datetime.now(timezone.utc)
        created = Incident(
            title=incident.title,
            description=incident.description,
            priority=incident.priority,
            status=IncidentStatus.OPEN,
            component=incident.component,
            created_at=now,
            updated_at=now,
        )
        self._db.add(created)
        self._db.commit()
        self._db.refresh(created)
        return IncidentRead.model_validate(created)

    def get_all_incidents(self) -> list[IncidentRead]:
        incidents = self._db.scalars(
            select(Incident).order_by(Incident.id)
        ).all()
        return [IncidentRead.model_validate(incident) for incident in incidents]

    def get_incident(self, incident_id: int) -> IncidentRead | None:
        incident = self._db.get(Incident, incident_id)
        return IncidentRead.model_validate(incident) if incident is not None else None

    def update_incident(
        self,
        incident_id: int,
        updates: IncidentUpdate,
    ) -> IncidentRead | None:
        incident = self._db.get(Incident, incident_id)
        if incident is None:
            return None

        for field, value in updates.model_dump(exclude_unset=True).items():
            setattr(incident, field, value)
        incident.updated_at = datetime.now(timezone.utc)
        self._db.commit()
        self._db.refresh(incident)
        return IncidentRead.model_validate(incident)

    def delete_incident(self, incident_id: int) -> bool:
        incident = self._db.get(Incident, incident_id)
        if incident is None:
            return False

        self._db.delete(incident)
        self._db.commit()
        return True
