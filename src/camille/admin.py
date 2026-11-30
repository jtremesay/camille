# Camille - A chatbot
# Copyright (C) Jonathan Tremesaygues <jonathan@tremesaygues.eu>
#
# This program is free software: you can redistribute it and/or modify it
# under the terms of the GNU Affero General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU Affero General Public License for more details.
#
# You should have received a copy of the GNU Affero General Public License
# along with this program. If not, see <https://www.gnu.org/licenses/>.
from django.contrib import admin

from .models import (
    AgentConfiguration,
    GeminiCredentials,
    MattermostUserLink,
    OpenAICompatibleCredentials,
)


@admin.register(AgentConfiguration)
class AgentConfigurationAdmin(admin.ModelAdmin):
    list_display = (
        "uuid",
        "user",
        "chat_model_name",
        "image_model_name",
    )


@admin.register(GeminiCredentials)
class GeminiCredentialsAdmin(admin.ModelAdmin):
    list_display = (
        "uuid",
        "user",
        "slug",
    )


@admin.register(OpenAICompatibleCredentials)
class OpenAICompatibleCredentialsAdmin(admin.ModelAdmin):
    list_display = (
        "uuid",
        "user",
        "slug",
        "base_url",
    )


@admin.register(MattermostUserLink)
class MattermostUserLinkAdmin(admin.ModelAdmin):
    list_display = (
        "uuid",
        "user",
        "mm_user_id",
    )
