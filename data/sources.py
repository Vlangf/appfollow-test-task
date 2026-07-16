from enum import Enum


class Source(str, Enum):
    APP_STORE = "App Store"
    GOOGLE_PLAY = "Google Play"
    TRUSTPILOT = "Trustpilot"
    MICROSOFT_XBOX = "Microsoft / Xbox"
    MAC_APP_STORE = "Mac App Store"
