from django.db import models


class OriginsDeal(models.Model):

    STATUS = (
        (1, "Отсутствует"),
        (2, "Получен"),
        (3, "Передан по ЭДО"),
        (4, "Несущественно"),
    )

    class Meta:
        abstract = True

    payment_order_incoming = models.PositiveSmallIntegerField(
        choices=STATUS,
        default=1,
        verbose_name="Входящее платежное поручение",
    )
    payment_order_outcoming = models.PositiveSmallIntegerField(
        choices=STATUS,
        default=1,
        verbose_name="Исходящее платежное поручение",
    )
    payment_order_outcoming_logic = models.PositiveSmallIntegerField(
        choices=STATUS,
        default=1,
        verbose_name="Исходящее платежное поручение логистика",
    )
    specification_seller = models.PositiveSmallIntegerField(
        choices=STATUS,
        default=1,
        verbose_name="Спецификация от продавца",
    )
    account_to_seller = models.PositiveSmallIntegerField(
        choices=STATUS,
        default=1,
        verbose_name="Счет на оплату продавцу",
    )
    seller_cliam = models.PositiveSmallIntegerField(
        choices=STATUS,
        default=1,
        verbose_name="Претензия поставщику",
    )
    seller_torg2 = models.PositiveSmallIntegerField(
        choices=STATUS,
        default=1,
        verbose_name="Торг 2",
    )
    specification_buyer = models.PositiveSmallIntegerField(
        choices=STATUS,
        default=1,
        verbose_name="Спецификация от покупателя",
    )
    account_to_buyer = models.PositiveSmallIntegerField(
        choices=STATUS,
        default=1,
        verbose_name="Счет на оплату покупателю",
    )
    application_contract_logic = models.PositiveSmallIntegerField(
        choices=STATUS,
        default=1,
        verbose_name="Договор-заявка на транспорт",
    )
    account_to_logic = models.PositiveSmallIntegerField(
        choices=STATUS,
        default=1,
        verbose_name="Счет на транспорт",
    )
    UPD_incoming = models.PositiveSmallIntegerField(
        choices=STATUS,
        default=1,
        verbose_name="Входящая УПД",
    )
    invoice_for_additional_payment = models.PositiveSmallIntegerField(
        choices=STATUS,
        default=1,
        verbose_name="Счет на доплату",
    )
    account_invoicing_from_seller = models.PositiveSmallIntegerField(
        choices=STATUS,
        default=1,
        verbose_name="Счет-фактура от продавца",
    )
    product_invoice_from_seller = models.PositiveSmallIntegerField(
        choices=STATUS,
        default=1,
        verbose_name="Товарная накладная от продавца",
    )
    UPD_outgoing = models.PositiveSmallIntegerField(
        choices=STATUS,
        default=1,
        verbose_name="Исходящая УПД",
    )
    UPD_outgoing_signed = models.PositiveSmallIntegerField(
        choices=STATUS,
        default=1,
        verbose_name="Исходящая УПД подписанная",
    )
    account_invoicing_from_buyer = models.PositiveSmallIntegerField(
        choices=STATUS,
        default=1,
        verbose_name="Счет-фактура от покупателя",
    )
    product_invoice_from_buyer = models.PositiveSmallIntegerField(
        choices=STATUS,
        default=1,
        verbose_name="Товарная накладная от покупателя",
    )
    veterinary_certificate_buyer = models.PositiveSmallIntegerField(
        choices=STATUS,
        default=1,
        verbose_name="Ветеринарное свидетельство от покупателя",
    )
    veterinary_certificate_seller = models.PositiveSmallIntegerField(
        choices=STATUS,
        default=1,
        verbose_name="Ветеринарное свидетельство от продавца",
    )
    international_deal_CMR = models.PositiveSmallIntegerField(
        choices=STATUS,
        default=1,
        verbose_name="Международная сделка, ЦМР",
    )
    international_deal_TTN_seller = models.PositiveSmallIntegerField(
        choices=STATUS,
        default=1,
        verbose_name="Международная сделка, ТТН продавец",
    )
    international_deal_TTN_buyer = models.PositiveSmallIntegerField(
        choices=STATUS,
        default=1,
        verbose_name="Международная сделка, ТТН покупатель",
    )
    UPD_logic = models.PositiveSmallIntegerField(
        choices=STATUS,
        default=1,
        verbose_name="Транспортная УПД",
    )
    logic_act = models.PositiveSmallIntegerField(
        choices=STATUS,
        default=1,
        verbose_name="Акт Перевозчика",
    )
    logic_invoice = models.PositiveSmallIntegerField(
        choices=STATUS,
        default=1,
        verbose_name="Счет Фактура Перевозчика",
    )
    logic_torg12 = models.PositiveSmallIntegerField(
        choices=STATUS,
        default=1,
        verbose_name="Торг12 Перевозчика",
    )
    account_invoicing_logic = models.PositiveSmallIntegerField(
        choices=STATUS,
        default=1,
        verbose_name="Транспортная счет-фактура",
    )
    product_invoice_logic = models.PositiveSmallIntegerField(
        choices=STATUS,
        default=1,
        verbose_name="Транспортная товарная накладная",
    )
    procuratory_logic = models.PositiveSmallIntegerField(
        choices=STATUS,
        default=1,
        verbose_name="Доверенность на транспорт при доставке от продавца",
    )
