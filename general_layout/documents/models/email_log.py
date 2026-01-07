from django.db import models


class EmailLogAbs(models.Model):
    """
    need:
        add logic, if "sent" == 5 -> pretenzia

    """

    class Meta:
        abstract = True

    class EmailLogStatuses(models.TextChoices):
        "Статусы"

        new = "new", "Новый"
        mailing = "mailing", "Рассылается"
        penalty = "penalty", "Претензия"
        closed = "closed", "Закрыто"

    email_to = models.EmailField(
        blank=True,
        null=True,
        verbose_name="Email покупателя с просрочкой",
    )
    mail_body = models.TextField(
        blank=True,
        null=True,
        verbose_name="Отправленный текст",
    )
    mail_body_json = models.JSONField(
        blank=True,
        default=dict,
        verbose_name="Части текста",
    )
    entity_name = models.CharField(
        max_length=255,
        verbose_name="Наименование нашего юр. лица",
    )
    # {str(datetime.today()): {"status": status, "message": message}}
    history_json = models.JSONField(
        blank=True,
        default=dict,
        verbose_name="История отправок",
    )
    sent = models.IntegerField(
        default=0,
        verbose_name="Колличество отправок",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
    )
    sender_id = models.CharField(
        blank=True,
        null=True,
        max_length=50,
        verbose_name="ID user кто подтвердил",
    )
    status = models.CharField(
        max_length=100,
        choices=EmailLogStatuses.choices,
        default=EmailLogStatuses.new,
        verbose_name="Статус",
    )
