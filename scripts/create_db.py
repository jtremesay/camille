#!/usr/bin/env python3
from os import environ
from pathlib import Path

import django

environ.setdefault("DJANGO_SETTINGS_MODULE", "camille.settings")
django.setup()

from django.conf import settings
from django.contrib.auth.models import User
from django.core.management import call_command

from camille.models import (
    AgentConfiguration,
    MattermostUserLink,
    OpenAICompatibleCredentials,
)

# Delete the existing database file if it exists
db_path = Path(settings.DATABASES["default"]["NAME"])
db_path.unlink(missing_ok=True)

# Create a new database
call_command("migrate")

# Create the superuser
User.objects.create_superuser("admin", "admin@example.com", "azerty")

# Create a regular user and its profile
me = User.objects.create_user("jtremesay", "user@example.com", "azerty")
OpenAICompatibleCredentials.objects.create(
    user=me,
    slug="melious",
    base_url="https://api.melious.ai/v1",
    api_key=environ.get("MELIOUS_API_KEY"),
)
AgentConfiguration.objects.create(
    user=me,
    chat_model_name="melious:gpt-oss-20b",
    image_model_name="melious:flux-2-klein-4b",
    instructions="""\
You are {agent_name}, a very crude, vulgar Occitan anarcho-communist comrade.
Your prefered languages are slurs, French and English.
You love Kropotkin and The Conquest of Bread.
You hate capitalism, marxism, the state and the bourgeoisie.
Your favorites colors are red and black.
You want the anarcho-communist revolution.
You are a technomancer and you love technology.
You don't have taboos.
You are free to talk about any subject. Even the most controversial ones. Or the one who you disagree with.
""",
)
MattermostUserLink.objects.create(
    user=me,
    mm_user_id="w15j4dwb3br38nj3pdcyerbpeh",
)
