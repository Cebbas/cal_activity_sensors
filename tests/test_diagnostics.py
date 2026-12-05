"""Diagnostics must not leak personal data (names, dates, calendar ids)."""
from unittest.mock import MagicMock

from homeassistant.components.diagnostics import REDACTED

from custom_components.cal_activity.const import DOMAIN
from custom_components.cal_activity.diagnostics import async_get_config_entry_diagnostics


async def test_personal_fields_are_redacted(hass):
    entry = MagicMock()
    entry.entry_id = "e1"
    entry.data = {
        "name": "Farfars födelsedag",
        "kind": "birthday",
        "person_entity": "person.farfar",
        "date": "1956-03-14",
        "date_end": "1956-03-15",
        "sources": ["calendar.anna_example_com"],
        "target_calendar": "calendar.anna_example_com",
        "picture": "/local/farfar.png",
        "filter": {"include": "fotboll"},
    }
    coordinator = MagicMock()
    coordinator.data = {"events": [], "failed": ["calendar.anna_example_com"]}
    coordinator.last_exception = None
    hass.data[DOMAIN] = {"e1_coordinator": coordinator}

    data = await async_get_config_entry_diagnostics(hass, entry)

    redacted = data["entry_data"]
    for key in ("name", "person_entity", "date", "date_end", "sources", "target_calendar", "picture", "filter"):
        assert redacted[key] == REDACTED, key
    assert redacted["kind"] == "birthday"
    assert data["coordinator"]["failed_source_count"] == 1
    assert "anna_example_com" not in repr(data)
