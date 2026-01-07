from general_layout.documents.models.email_log import EmailLogAbs

from config.settings import PENALTY_COUNT


class EmailLog(EmailLogAbs):

    class Meta:
        db_table = "EmailLog"
        verbose_name = "Лог отправки по просрочке"
        verbose_name_plural = "Лог отправки по просрочке"
        ordering = ["pk"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def save(self, *args, **kwargs):
        if self.sent >= PENALTY_COUNT:
            self.status = "penalty"
        super(EmailLog, self).save(*args, **kwargs)

    def __str__(self):
        return f"Лог по просрочке №{self.pk}"
