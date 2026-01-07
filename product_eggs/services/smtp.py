import logging

from django.core.mail import EmailMultiAlternatives, get_connection

logger = logging.getLogger(__name__)


def send_custom_email(
    subject: str,
    body: str,
    html_body: str,
    from_email: str,
    to: list[str],
    config: dict,
) -> bool:
    try:
        connection = get_connection(
            host=config["host"],
            port=config["port"],
            username=config["user"],
            password=config["password"],
            use_ssl=True,
        )
        msg = EmailMultiAlternatives(
            subject=subject,
            body=body,
            from_email=from_email,
            to=to,
            connection=connection,
        )
        msg.attach_alternative(html_body, "text/html")
        msg.send()
        return True
    except Exception as e:
        logger.warning("send_custom_email error: %s", e)
        raise
