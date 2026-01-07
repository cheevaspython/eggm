from django.db import models


class PersonalSalaryBalance(models.Model):

    class Meta:
        abstract = True

    cur_balance = models.FloatField(
        default=0,
        verbose_name='Текущий баланс',
    )
    history = models.JSONField(
        blank=True,
        default=dict,
        verbose_name='История',
    )
    month_hash_dict = models.JSONField(
        blank=True,
        default=dict,
        verbose_name='Таблица значений на 1ое',
    )
    arch_sync = models.JSONField(
        blank=True,
        default=dict,
        verbose_name='Архив',
    )

