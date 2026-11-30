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
from typing import cast
from uuid import uuid7

from django.db import models
from encrypted_fields.fields import EncryptedCharField
from polymorphic.models import PolymorphicModel
from pydantic_ai.images import ImageGenerationModel
from pydantic_ai.images.google import GoogleImageGenerationModel
from pydantic_ai.images.openai import OpenAIImageGenerationModel
from pydantic_ai.models import Model
from pydantic_ai.models.google import GoogleModel
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers import Provider
from pydantic_ai.providers.google import GoogleProvider
from pydantic_ai.providers.openai_compatible import OpenAICompatibleProvider


class AgentConfiguration(models.Model):
    objects = models.Manager()  # Make linter happy

    uuid = models.UUIDField(default=uuid7, editable=False, primary_key=True)

    user = models.OneToOneField("auth.User", on_delete=models.CASCADE)

    chat_model_name = models.CharField(max_length=255, blank=True, null=True)
    image_model_name = models.CharField(max_length=255, blank=True, null=True)

    instructions = models.TextField(blank=True, null=True)

    def get_chat_model(self) -> Model | None:
        if not self.chat_model_name:
            return None

        provider_name, model_name = cast(str, self.chat_model_name).split(
            ":", maxsplit=1
        )
        provider_credentials = ProviderCredentials.objects.get(
            slug=provider_name, user=self.user
        )

        return provider_credentials.get_chat_model(model_name)

    def get_image_model(self) -> ImageGenerationModel | None:
        if not self.image_model_name:
            return None

        provider_name, model_name = cast(str, self.image_model_name).split(
            ":", maxsplit=1
        )
        provider_credentials = ProviderCredentials.objects.get(
            slug=provider_name, user=self.user
        )

        return provider_credentials.get_image_model(model_name)


class ProviderCredentials(PolymorphicModel):
    uuid = models.UUIDField(default=uuid7, editable=False, primary_key=True)
    user = models.ForeignKey("auth.User", on_delete=models.CASCADE)
    slug = models.SlugField()

    class Meta:
        unique_together = (("slug", "user"),)

    def get_provider(self) -> Provider:
        raise NotImplementedError()

    def get_chat_model(self, model_name: str) -> Model:
        raise NotImplementedError()

    def get_image_model(self, model_name: str) -> ImageGenerationModel:
        raise NotImplementedError()


class GeminiCredentials(ProviderCredentials):
    api_key = EncryptedCharField(max_length=255)

    def get_provider(self) -> Provider:
        return GoogleProvider(api_key=cast(str, self.api_key))

    def get_chat_model(self, model_name: str) -> GoogleModel:
        return GoogleModel(model_name=model_name, provider=self.get_provider())

    def get_image_model(self, model_name: str) -> GoogleImageGenerationModel:
        return GoogleImageGenerationModel(
            model_name=model_name, provider=self.get_provider()
        )


class OpenAICompatibleCredentials(ProviderCredentials):
    base_url = models.URLField()
    api_key = EncryptedCharField(max_length=255, blank=True, null=True)

    def get_provider(self) -> Provider:
        return OpenAICompatibleProvider(
            name=cast(str, self.slug),
            base_url=cast(str, self.base_url),
            api_key=cast(str, self.api_key),
        )

    def get_chat_model(self, model_name: str) -> OpenAIChatModel:
        return OpenAIChatModel(model_name=model_name, provider=self.get_provider())

    def get_image_model(self, model_name: str) -> OpenAIImageGenerationModel:
        return OpenAIImageGenerationModel(
            model_name=model_name, provider=self.get_provider()
        )


class MattermostUserLink(models.Model):
    objects = models.Manager()  # Make linter happy

    uuid = models.UUIDField(default=uuid7, editable=False, primary_key=True)
    user = models.OneToOneField("auth.User", on_delete=models.CASCADE)
    mm_user_id = models.CharField(max_length=255, unique=True)
