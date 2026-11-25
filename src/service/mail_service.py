"""The only email we send is the agent invite."""

from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError

from src.utils.aws import aws_client
from src.utils.config import settings
from src.utils.logger import logger


def send_email(to: str, subject: str, body: str) -> None:
    """Sends with AWS SES. Without SOURCE_EMAIL (testing) it only writes the email to the log."""
    if not settings.SOURCE_EMAIL:
        logger.info("EMAIL NOT SENT (SOURCE_EMAIL not set). to=%s subject=%s\n%s", to, subject, body)
        return
    try:
        ses = aws_client("ses", config=Config(connect_timeout=3, read_timeout=5, retries={"max_attempts": 2}))
        ses.send_email(
            Destination={"ToAddresses": [to]},
            Message={
                "Subject": {"Charset": "UTF-8", "Data": subject},
                "Body": {"Text": {"Charset": "UTF-8", "Data": body}},
            },
            Source=settings.SOURCE_EMAIL,
        )
        logger.info("email sent to=%s subject=%s", to, subject)
    except (BotoCoreError, ClientError):
        # the account already exists, so keep the text in the log so the password isn't lost
        logger.exception("EMAIL FAILED to=%s subject=%s\n%s", to, subject, body)


def agent_invite(user, temp_password: str) -> None:
    send_email(
        user.email,
        "Your AssistHub agent account",
        f"Hi {user.name},\n\nA manager created an agent account for you on AssistHub.\n\n"
        f"Sign in at {settings.FRONTEND_URL}/index.html\nEmail: {user.email}\n"
        f"Temporary password: {temp_password}\n\n"
        "You'll be asked to choose your own password the first time you sign in.",
    )