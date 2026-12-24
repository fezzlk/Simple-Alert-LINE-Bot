import logging

from flask import Blueprint

from src.Infrastructure.Repositories import (
    artist_watch_repository,
    artist_source_cache_repository,
    habit_pending_confirmation_repository,
    habit_task_log_repository,
    habit_task_repository,
    line_user_repository,
    notification_schedule_repository,
    stock_repository,
    web_user_repository,
)
from src.middlewares.api_auth import internal_api_auth_required
from src.services import line_response_service
from src import config
from src.services.ArtistLiveSourceService import ArtistLiveSourceService
from src.services.ArtistLiveNotificationService import ArtistLiveNotificationService
from src.UseCases.Line.CheckArtistLiveUseCase import CheckArtistLiveUseCase
from src.UseCases.Line.RefreshArtistSourcesUseCase import RefreshArtistSourcesUseCase
from src.UseCases.Line.CheckExpiredStockUseCase import CheckExpiredStockUseCase
from src.UseCases.Line.CheckHabitTaskUseCase import CheckHabitTaskUseCase

api_blueprint = Blueprint('api_blueprint', __name__, url_prefix='/_api/v1')

'''
Endpoints for line push message
'''


@api_blueprint.route('/health', methods=['GET'])
def health():
    return {'status': 'ok'}, 200


@api_blueprint.route('/check_expire', methods=['post'])
@internal_api_auth_required
def check_expire():
    CheckExpiredStockUseCase(
        notification_schedule_repository=notification_schedule_repository,
        web_user_repository=web_user_repository,
        stock_repository=stock_repository,
        line_response_service=line_response_service,
    ).execute()
    # Reuse the existing minute scheduler. Each artist is scanned once per JST day;
    # only one due artist is processed per call to keep requests short.
    artist_idle = False
    try:
        result = CheckArtistLiveUseCase(
            repository=artist_watch_repository,
            web_user_repository=web_user_repository,
            line_user_repository=line_user_repository,
            source_service=ArtistLiveSourceService(config.BRAVE_SEARCH_API_KEY, cache_repository=artist_source_cache_repository),
            notification_service=ArtistLiveNotificationService(),
        ).execute()
        artist_idle = result.get('status') == 'idle'
    except Exception:
        # A source outage must not prevent existing stock reminders from succeeding.
        logging.getLogger(__name__).warning('Artist watch batch failed; stock check completed.')
    # Never stack the shared six-second fetch on an eighteen-second artist scan.
    # Artist checks / notification retries take priority; idle ticks refresh one
    # public source. No new scheduler or longer worker timeout is required.
    if artist_idle:
        try:
            RefreshArtistSourcesUseCase(artist_source_cache_repository, artist_watch_repository).execute()
        except Exception:
            logging.getLogger(__name__).warning('Shared artist source refresh failed; existing reminders continue.')
    return 'done'


@api_blueprint.route('/check_habit_tasks', methods=['post'])
@internal_api_auth_required
def check_habit_tasks():
    CheckHabitTaskUseCase(
        line_user_repository=line_user_repository,
        web_user_repository=web_user_repository,
        habit_task_repository=habit_task_repository,
        habit_task_log_repository=habit_task_log_repository,
        habit_pending_confirmation_repository=habit_pending_confirmation_repository,
        line_response_service=line_response_service,
    ).execute()
    return 'done'


@api_blueprint.route('/send_weekly_habit_calendar', methods=['post'])
@internal_api_auth_required
def send_weekly_habit_calendar():
    # 週次カレンダー画像の配信は停止中（再開の条件は AGENTS.md を参照）。
    # Cloud Scheduler のジョブは残っているため、何も送らず成功を返す。
    return 'disabled'
