from unittest.mock import MagicMock

from src import app, config
from src.routes import api


def test_weekly_habit_calendar_sends_nothing(monkeypatch):
    line = MagicMock()
    monkeypatch.setattr(api, 'line_response_service', line)
    monkeypatch.setattr(config, 'IS_DEVELOPMENT', False)
    monkeypatch.setattr(config, 'INTERNAL_API_KEY', 'test-key')

    response = app.test_client().post(
        '/_api/v1/send_weekly_habit_calendar', headers={'X-API-Key': 'test-key'}
    )

    assert response.status_code == 200
    assert line.method_calls == []


def test_habit_calendar_image_is_not_served():
    response = app.test_client().get('/_api/v1/habit_calendar/token.png')

    assert response.status_code == 404
