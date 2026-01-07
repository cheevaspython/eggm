from product_eggs.models.email_log import EmailLog
from product_eggs.tasks.smtp import send_email_from_differend_mails

ENTITYS = {
    "Пилигрим": "5612163931",
    "Меркурий": "5048057438",
}


def mailings_penalty():
    logs = EmailLog.objects.filter(status="mailing")
    for log in logs:
        send_email_from_differend_mails.delay(
            mail_body=log.mail_body,
            email_to=log.email_to,
            entity_name=log.entity_name,
            log_id=log.pk,
            sender_id=log.sender_id,
            sender=ENTITYS[log.entity_name],
        )
