from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from src.incident_api.schemas import (
    IncidentCreate,
    IncidentPriority,
    IncidentRead,
    IncidentStatus,
    IncidentUpdate,
)


def test_incident_create_accepts_valid_incident():
    incident = IncidentCreate(
        title="Database unavailable",
        description="The primary database is unreachable.",
        priority=IncidentPriority.HIGH,
        component="database",
    )

    assert incident.title == "Database unavailable"
    assert incident.description == "The primary database is unreachable."
    assert incident.priority is IncidentPriority.HIGH
    assert incident.component == "database"


def test_incident_create_defaults_priority_to_medium():
    incident = IncidentCreate(title="Service unavailable")

    assert incident.priority is IncidentPriority.MEDIUM
    assert incident.description is None
    assert incident.component is None


def test_incident_create_rejects_empty_title():
    with pytest.raises(ValidationError):
        IncidentCreate(title="")


def test_incident_create_rejects_title_over_100_characters():
    with pytest.raises(ValidationError):
        IncidentCreate(title="x" * 101)


def test_incident_create_rejects_invalid_priority():
    with pytest.raises(ValidationError):
        IncidentCreate(title="Service unavailable", priority="URGENT")


def test_incident_read_validates_complete_incident():
    timestamp = datetime(2026, 12, 30, 12, 0, tzinfo=UTC)

    incident = IncidentRead(
        id=1,
        title="Database unavailable",
        description="The primary database is unreachable.",
        priority=IncidentPriority.CRITICAL,
        status=IncidentStatus.IN_PROGRESS,
        component="database",
        created_at=timestamp,
        updated_at=timestamp,
    )

    assert incident.id == 1
    assert incident.priority is IncidentPriority.CRITICAL
    assert incident.status is IncidentStatus.IN_PROGRESS
    assert incident.created_at == timestamp
    assert incident.updated_at == timestamp


@pytest.mark.parametrize("field", ["title", "priority", "status"])
def test_incident_update_rejects_explicit_null_values(field):
    with pytest.raises(ValidationError):
        IncidentUpdate.model_validate({field: None})


def test_incident_update_accepts_omitted_fields():
    incident_update = IncidentUpdate()

    assert incident_update.model_fields_set == set()
