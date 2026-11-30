from asyncio import TaskGroup
from json import loads as json_loads
from types import TracebackType
from typing import Self

from django.contrib.auth.models import User
from httpx2 import AsyncClient
from httpx2.websockets import AsyncWebSocketSession

from .models import AgentConfiguration


class MattermostAgent:
    def __init__(self, base_url: str, access_token: str) -> None:
        self._http_client = AsyncClient(
            base_url=base_url + "/api/v4/",
            headers={"Authorization": f"Bearer {access_token}"},
        )
        self._ws_client: AsyncWebSocketSession | None = None
        self.me_id: str | None = None
        self.me_username: str | None = None

    async def __aenter__(self) -> Self:
        await self._http_client.__aenter__()

        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        await self._http_client.__aexit__(exc_type, exc_val, exc_tb)

    async def fetch_me(self) -> None:
        response = await self._http_client.get("users/me")
        response.raise_for_status()
        data = response.json()
        self.me_id = data["id"]
        self.me_username = data["username"]

    async def run(self) -> None:
        await self.fetch_me()

        async with self._http_client.websocket("websocket") as ws:
            self._ws_client = ws

            async with TaskGroup() as tg:
                while True:
                    event = await ws.receive_json()
                    tg.create_task(self.handle_event(event))

    async def handle_event(self, event: dict) -> None:
        # Ignore non post events
        if event["event"] != "posted":
            return

        event_data = event["data"]

        # Ignore posts that do not mention us
        if (
            mentions_data := event_data.get("mentions")
        ) is None or self.me_id not in json_loads(mentions_data):
            return

        post_data = json_loads(event_data["post"])
        user_id = post_data["user_id"]

        # Ignore posts made by ourselves
        if user_id == self.me_id:
            return

        post_id = post_data["id"]
        root_id = root_id if (root_id := post_data["root_id"]) != "" else post_id
        channel_id = post_data["channel_id"]

        # Get the user associated with the Mattermost user ID
        try:
            user = await User.objects.aget(mattermostuserlink__mm_user_id=user_id)
        except User.DoesNotExist:
            await self.reply_to_post(
                channel_id=channel_id,
                root_id=root_id,
                message="You are not a registered user.",
            )
            return

        # Get the agent configuration for the user
        try:
            agent_config = await AgentConfiguration.objects.aget(user=user)
        except AgentConfiguration.DoesNotExist:
            await self.reply_to_post(
                channel_id=channel_id,
                root_id=root_id,
                message="You do not have a configured agent.",
            )
            return

        print(post_data)

    async def reply_to_post(
        self,
        channel_id: str,
        root_id: str,
        message: str,
        file_ids: list[str] | None = None,
    ) -> None:
        payload = {
            "channel_id": channel_id,
            "root_id": root_id,
            "message": message,
        }
        if file_ids is not None:
            payload["file_ids"] = file_ids

        response = await self._http_client.post("posts", json=payload)
        response.raise_for_status()
