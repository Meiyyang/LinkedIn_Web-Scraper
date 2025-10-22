import os
from dataclasses import dataclass
from dotenv import load_dotenv


def str_to_bool(value: str, default: bool = True) -> bool:
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "y"}


@dataclass
class Settings:
    linkedin_email: str | None
    linkedin_password: str | None
    linkedin_li_at_cookie: str | None
    target_profile_url: str

    openai_api_key: str

    smtp_host: str
    smtp_port: int
    smtp_username: str
    smtp_password: str
    email_from: str
    email_to: str

    post_limit: int
    headless: bool


def get_settings() -> Settings:
    load_dotenv()

    target_profile_url = os.getenv("TARGET_PROFILE_URL")
    if not target_profile_url:
        raise ValueError("TARGET_PROFILE_URL is required")

    openai_api_key = os.getenv("OPENAI_API_KEY")
    if not openai_api_key:
        raise ValueError("OPENAI_API_KEY is required")

    smtp_host = os.getenv("SMTP_HOST")
    smtp_username = os.getenv("SMTP_USERNAME")
    smtp_password = os.getenv("SMTP_PASSWORD")
    email_from = os.getenv("EMAIL_FROM")
    email_to = os.getenv("EMAIL_TO")

    if not all([smtp_host, smtp_username, smtp_password, email_from, email_to]):
        raise ValueError("SMTP_HOST, SMTP_USERNAME, SMTP_PASSWORD, EMAIL_FROM, EMAIL_TO are required")

    settings = Settings(
        linkedin_email=os.getenv("LINKEDIN_EMAIL"),
        linkedin_password=os.getenv("LINKEDIN_PASSWORD"),
        linkedin_li_at_cookie=os.getenv("LINKEDIN_LI_AT_COOKIE"),
        target_profile_url=target_profile_url,
        openai_api_key=openai_api_key,
        smtp_host=smtp_host,
        smtp_port=int(os.getenv("SMTP_PORT", "587")),
        smtp_username=smtp_username,
        smtp_password=smtp_password,
        email_from=email_from,
        email_to=email_to,
        post_limit=int(os.getenv("POST_LIMIT", "5")),
        headless=str_to_bool(os.getenv("HEADLESS", "true")),
    )
    return settings
