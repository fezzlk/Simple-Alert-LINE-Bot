from linebot.v3.messaging import ApiException, PushMessageRequest, TextMessage

from src import config
from src.Domains.Entities.ArtistWatch import ConcertEvent
from src.line_bot_api import line_bot_api


class NotificationUnavailable(Exception):
    pass


class ArtistLiveNotificationService:
    def send(self, line_user_id: str, artist_name: str, pending: dict) -> None:
        if not config.LINEBOT_CHANNEL_ACCESS_TOKEN:
            raise NotificationUnavailable("LINE通知が未設定です。")
        quota = line_bot_api.get_message_quota(_request_timeout=2)
        consumption = line_bot_api.get_message_quota_consumption(_request_timeout=2)
        limit = min(getattr(quota, "value", 0) or 0, 190)
        if quota.type != "limited" or consumption.total_usage >= limit:
            raise NotificationUnavailable("LINEの月間通知上限に達したため送信を保留しています。")
        event = ConcertEvent.from_dict(pending["event"])
        if event.status == "cancelled":
            label = "公演中止"
        elif event.status == "postponed":
            label = "公演延期"
        else:
            label = "公演情報の更新" if pending.get("is_update") else "ライブ情報を発見"
        lines = [f"🎵 {label}", artist_name, event.title,
                 f"{event.event_date:%Y/%m/%d} · {event.venue}"]
        if event.ticket_info:
            lines.append(f"チケット発売情報: {event.ticket_info}")
        lines.append(event.source_url)
        try:
            line_bot_api.push_message(
                PushMessageRequest(to=line_user_id, messages=[TextMessage(text="\n".join(lines)[:4500])]),
                x_line_retry_key=pending["retry_key"], _request_timeout=3)
        except ApiException as error:
            # A retry of an accepted request is a successful delivery for our outbox.
            headers = {key.lower(): value for key, value in (error.headers or {}).items()}
            if error.status != 409 or not headers.get("x-line-accepted-request-id"):
                raise NotificationUnavailable("LINE送信に失敗したため再試行を待っています。") from None

