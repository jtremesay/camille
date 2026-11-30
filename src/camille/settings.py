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
from os import environ
from pathlib import Path

import logfire
from dj_database_url import config as db_config
from dotenv import load_dotenv

load_dotenv()

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path.cwd().resolve()

# Quick-start development settings - unsuitable for production
# See https://docs.djangoproject.com/en/6.1/howto/deployment/checklist/

SECRET_KEY = environ["CAMILLE_SECRET_KEY"]
SECRET_KEY_FALLBACKS = (
    secret_key_fallbacks.split(",")
    if (secret_key_fallbacks := environ.get("CAMILLE_SECRET_KEY_FALLBACKS")) is not None
    else []
)

SALT_KEY = environ["CAMILLE_SALT_KEY"]
SALT_KEY_FALLBACKS = (
    salt_key_fallbacks.split(",")
    if (salt_key_fallbacks := environ.get("CAMILLE_SALT_KEY_FALLBACKS")) is not None
    else []
)

DEBUG = environ.get("CAMILLE_DEBUG", "").lower() in ("true", "1", "yes", "on")
ALLOWED_HOSTS = environ.get("CAMILLE_ALLOWED_HOSTS", "localhost").split(",")
CSRF_TRUSTED_ORIGINS = [
    f"https://{host}" if host != "localhost" else f"http://{host}"
    for host in ALLOWED_HOSTS
]
MAIN_HOST = ALLOWED_HOSTS[0]

# Application definition
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "polymorphic",
    "camille",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "camille.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

ASGI_APPLICATION = "camille.asgi.application"
WSGI_APPLICATION = "camille.wsgi.application"


# Database
# https://docs.djangoproject.com/en/6.1/ref/settings/#databases

DATABASES = {"default": db_config(default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}")}


# Password validation
# https://docs.djangoproject.com/en/6.1/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]


# Internationalization
# https://docs.djangoproject.com/en/6.1/topics/i18n/

LANGUAGE_CODE = environ.get("CAMILLE_LANGUAGE_CODE", "en-us")
TIME_ZONE = environ.get("CAMILLE_TIME_ZONE", "UTC")
USE_I18N = True
USE_TZ = True


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/6.1/howto/static-files/

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "static"

# Email
# https://docs.djangoproject.com/en/6.1/topics/email/#topic-email-configuration

MAILERS = {
    "default": {
        "BACKEND": "django.core.mail.backends.console.EmailBackend",
    },
}

# Mattermost
MATTERMOST_BASE_URL = environ.get("CAMILLE_MATTERMOST_BASE_URL")
MATTERMOST_ACCESS_TOKEN = environ.get("CAMILLE_MATTERMOST_ACCESS_TOKEN")

# Logfire
logfire.configure(send_to_logfire="if-token-present")
logfire.instrument_pydantic_ai()
