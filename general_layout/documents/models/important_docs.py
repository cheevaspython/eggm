from datetime import datetime
from django.db import models


class ImportantDocuments(models.Model):

    class Meta:
        abstract = True

    document_date = models.DateField(
        verbose_name='Дата документа',
    )
    number = models.CharField(
        max_length=100,
        verbose_name='Номер документа',
    )
    client_inn = models.CharField(
        max_length=100,
        verbose_name='ИНН клиента',
    )
    client_kpp = models.CharField(
        max_length=100, null=True,
        verbose_name='ИНН клиента',
    )
    pay_quantity = models.CharField(
        max_length=100,
        verbose_name='Сумма документа',
    )
    pay_entity = models.CharField(
        max_length=100,
        verbose_name='Организация',
    )
    contract_code_1C = models.CharField(
        max_length=100,
        verbose_name='Код договора из 1С',
    )


class PaymentsModel(ImportantDocuments):

    class Meta:
        abstract = True

    PAYMENT_TYPE_BOOK = (
        (1, 'Поступление'),
        (2, 'Списание'),
    )
    payment_order = models.FileField(
        blank=True, null=True,
        upload_to=(f'uploads/deal_docs/payments/{datetime.today().year}/{datetime.today().month}/' +
                   f'{datetime.today().day}/{datetime.today().hour}-{datetime.today().minute}-{datetime.today().second}/'),
        verbose_name='Платежное поручение',
    )
    payment_type = models.PositiveSmallIntegerField(
        choices=PAYMENT_TYPE_BOOK,
        default=1, verbose_name='Тип платежки',
    )
    upd_number = models.CharField(
        max_length=100, null=True,
        verbose_name='Номер связанной УПД',
    )


class UPDModel(ImportantDocuments):

    class Meta:
        abstract = True

    UPD_TYPE_BOOK = (
        (1, 'Поступление Товаров и Услуг'),
        (2, 'Реализация Товаров и Услуг'),
    )
    payment_order = models.FileField(
        blank=True, null=True,
        upload_to=(f'uploads/deal_docs/UPD/{datetime.today().year}/{datetime.today().month}/' +
                   f'{datetime.today().day}/{datetime.today().hour}-{datetime.today().minute}-{datetime.today().second}/'),
        verbose_name='Платежное поручение',
    )
    payment_type = models.PositiveSmallIntegerField(
        choices=UPD_TYPE_BOOK,
        default=1, verbose_name='Тип платежки',
    )
    origin = models.BooleanField(
        editable=True, default=False,
        verbose_name='Оригинал на руках',
    )
    deal_id_from_1c = models.CharField(
        max_length=100, null=True,
        verbose_name='Номер сделки из 1С',
    )
