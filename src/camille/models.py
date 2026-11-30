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
from django.db import models
from encrypted_fields.fields import EncryptedCharField
from polymorphic.models import PolymorphicModel


class AgentConfiguration(models.Model):
    objects = models.Manager()  # Make linter happy

    user = models.OneToOneField("auth.User", on_delete=models.CASCADE)

    chat_model_name = models.CharField(max_length=255, blank=True, null=True)
    image_model_name = models.CharField(max_length=255, blank=True, null=True)

    instructions = models.TextField(blank=True, null=True)


class ProviderCredentials(PolymorphicModel):
    slug = models.SlugField()
    user = models.ForeignKey("auth.User", on_delete=models.CASCADE)

    class Meta:
        abstract = True
        unique_together = (("slug", "user"),)


class GeminiCredentials(ProviderCredentials):
    api_key = EncryptedCharField(max_length=255)


class OpenAICompatibleCredentials(ProviderCredentials):
    base_url = models.URLField()
    api_key = EncryptedCharField(max_length=255, blank=True, null=True)
