#!/usr/bin/env python3
from os import environ

import django

environ.setdefault("DJANGO_SETTINGS_MODULE", "camille.settings")
django.setup()


from typing import cast

from pydantic_ai import Agent
from pydantic_ai.capabilities.image_generation import ImageGeneration

from camille.models import AgentConfiguration

agent_config = cast(
    AgentConfiguration, AgentConfiguration.objects.get(user__username="jtremesay")
)

agent = Agent(
    model=agent_config.get_chat_model(),
    system_prompt=cast(str, agent_config.instructions),
    capabilities=[ImageGeneration(fallback_image_model=agent_config.get_image_model())],
)
agent.to_cli_sync()
