import logging
from datetime import datetime
from typing import Literal

from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail
from django.utils.html import strip_tags

from product_eggs.models.email_log import EmailLog
from product_eggs.services.smtp import send_custom_email

logger = logging.getLogger(__name__)


@shared_task(
    bind=True,
    time_limit=30,
    soft_time_limit=20,
)
def send_email(
    self,
    mail_body: str,
    email_to: str,
    entity_name: str,
    log_id: str,
    sender_id: str,
) -> None:
    theme = f"Сообщение от {entity_name}"
    status = "pending"
    sent = 0
    error_message = ""

    try:
        text_body = strip_tags(mail_body)
        result = send_mail(
            subject=theme,
            message=text_body,
            from_email=settings.EMAIL_HOST_USER,
            recipient_list=[email_to],
            html_message=mail_body,
        )
        if result:
            status = "success"
            sent = 1
        else:
            status = "failed"
    except Exception as e:
        status = "error"
        error_message = str(e)
        logger.warning("Error sending email: %s", error_message)
        self.retry(exc=e, countdown=10, max_retries=3)

    try:
        log = EmailLog.objects.get(pk=log_id)
        log.sent += sent
        if log.status == "new":
            log.mail_body = mail_body
            log.email_to = email_to
            log.sender_id = sender_id
            log.status = "mailing"
        log.history_json.update(
            {str(datetime.today()): {"status": status, "message": error_message}}
        )
        log.save()
    except Exception as e:
        logger.warning("Error updating EmailLog: %s", e)


@shared_task(bind=True, time_limit=30, soft_time_limit=20)
def send_email_from_differend_mails(
    self,
    mail_body: str,
    email_to: str,
    entity_name: str,
    log_id: str,
    sender_id: str,
    sender: Literal["5048057438", "5612163931"] = "5048057438",
) -> None:
    from django.conf import settings

    theme = f"Сообщение от {entity_name}"
    status = "pending"
    sent = 0
    error_message = ""

    try:
        text_body = strip_tags(mail_body)
        config = settings.EMAIL_CONFIGS.get(sender)
        from_email = config["user"]

        result = send_custom_email(
            subject=theme,
            body=text_body,
            html_body=mail_body,
            from_email=from_email,
            to=[email_to],
            config=config,
        )
        if result:
            status = "success"
            sent = 1
        else:
            status = "failed"

    except Exception as e:
        status = "error"
        error_message = str(e)
        logger.warning("Error sending email: %s", error_message)
        self.retry(exc=e, countdown=10, max_retries=3)

    try:
        log = EmailLog.objects.get(pk=log_id)
        log.sent += sent
        if log.status == "new":
            log.mail_body = mail_body
            log.email_to = email_to
            log.sender_id = sender_id
            log.status = "mailing"
        log.history_json.update(
            {str(datetime.today()): {"status": status, "message": error_message}}
        )
        log.save()
    except Exception as e:
        logger.warning("Error updating EmailLog: %s", e)
