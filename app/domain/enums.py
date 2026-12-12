from enum import StrEnum


class AppEnvironment(StrEnum):
    DEVELOPMENT = "development"
    TEST = "test"
    PRODUCTION = "production"


class RoleCode(StrEnum):
    ADMIN = "admin"
    EDITOR = "editor"


class Locale(StrEnum):
    ES = "es"
    EN = "en"


class ContactRequestStatus(StrEnum):
    NEW = "new"
    CONTACTED = "contacted"
    QUALIFIED = "qualified"
    WON = "won"
    LOST = "lost"


class LegalDocumentCode(StrEnum):
    TERMS = "terms"
    PRIVACY = "privacy"


class SocialNetwork(StrEnum):
    FACEBOOK = "facebook"
    INSTAGRAM = "instagram"
    LINKEDIN = "linkedin"
    X = "x"
    YOUTUBE = "youtube"
    TIKTOK = "tiktok"
    WHATSAPP = "whatsapp"
