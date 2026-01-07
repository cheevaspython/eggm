from datetime import datetime

from django.db import models


class DocumentsDealModel(models.Model):

    class Meta:
        abstract = True

    edo_seller_documents = models.BooleanField(
        editable=True,
        default=False,
        verbose_name="Документооборот с продавцом по ЭДО",
    )
    edo_buyer_documents = models.BooleanField(
        editable=True,
        default=False,
        verbose_name="Документооборот с покупателем по ЭДО",
    )
    edo_logic_documents = models.BooleanField(
        editable=True,
        default=False,
        verbose_name="Документооборот с переозчиком по ЭДО",
    )
    data_number_json = models.JSONField(
        blank=True,
        default=dict,
        verbose_name="Даты и номера форма 1",
    )
    data_number_json_cash = models.JSONField(
        blank=True,
        default=dict,
        verbose_name="Даты и номера форма 2",
    )
    tmp_json = models.JSONField(
        blank=True,
        default=dict,
        verbose_name="temp json",
    )
    deferred_payment = models.JSONField(
        blank=True,
        default=dict,
        verbose_name="Отложенный платеж, при оплате на стадии заявки",
    )
    payment_for_contract = models.BooleanField(
        editable=True,
        default=False,
        verbose_name="Оплата по основному договору",
    )
    deal_docs_links_json = models.JSONField(
        blank=True,
        default=dict,
        verbose_name="deal_docs_dict_json",
    )
    payment_order_incoming = models.FileField(
        blank=True,
        null=True,
        upload_to=(
            f"uploads/deal_docs/payment_order_incoming/{datetime.today().year}/{datetime.today().month}/"
            + f"{datetime.today().day}/{datetime.today().hour}-{datetime.today().minute}-{datetime.today().second}/"
        ),
        verbose_name="Входящее платежное поручение",
    )
    logic_act = models.FileField(
        blank=True,
        null=True,
        upload_to=(
            f"uploads/deal_docs/logic_act/{datetime.today().year}/{datetime.today().month}/"
            + f"{datetime.today().day}/{datetime.today().hour}-{datetime.today().minute}-{datetime.today().second}/"
        ),
        verbose_name="Акт Перевозчика",
    )
    seller_cliam = models.FileField(
        blank=True,
        null=True,
        upload_to=(
            f"uploads/deal_docs/seller_cliam/{datetime.today().year}/{datetime.today().month}/"
            + f"{datetime.today().day}/{datetime.today().hour}-{datetime.today().minute}-{datetime.today().second}/"
        ),
        verbose_name="Претензия поставщику",
    )
    seller_torg2 = models.FileField(
        blank=True,
        null=True,
        upload_to=(
            f"uploads/deal_docs/seller_torg2/{datetime.today().year}/{datetime.today().month}/"
            + f"{datetime.today().day}/{datetime.today().hour}-{datetime.today().minute}-{datetime.today().second}/"
        ),
        verbose_name="Торг 2",
    )
    logic_invoice = models.FileField(
        blank=True,
        null=True,
        upload_to=(
            f"uploads/deal_docs/logic_invoice/{datetime.today().year}/{datetime.today().month}/"
            + f"{datetime.today().day}/{datetime.today().hour}-{datetime.today().minute}-{datetime.today().second}/"
        ),
        verbose_name="Счет Фактура Перевозчика",
    )
    logic_torg12 = models.FileField(
        blank=True,
        null=True,
        upload_to=(
            f"uploads/deal_docs/logic_torg12/{datetime.today().year}/{datetime.today().month}/"
            + f"{datetime.today().day}/{datetime.today().hour}-{datetime.today().minute}-{datetime.today().second}/"
        ),
        verbose_name="Торг12 Перевозчика",
    )
    seller_torg12 = models.FileField(
        blank=True,
        null=True,
        upload_to=(
            f"uploads/deal_docs/seller_torg12/{datetime.today().year}/{datetime.today().month}/"
            + f"{datetime.today().day}/{datetime.today().hour}-{datetime.today().minute}-{datetime.today().second}/"
        ),
        verbose_name="Торг12 продавца",
    )
    payment_order_outcoming = models.FileField(
        blank=True,
        null=True,
        upload_to=(
            f"uploads/deal_docs/payment_order_outcoming/{datetime.today().year}/{datetime.today().month}/"
            + f"{datetime.today().day}/{datetime.today().hour}-{datetime.today().minute}-{datetime.today().second}/"
        ),
        verbose_name="Исходящее платежное поручение",
    )
    payment_order_outcoming_bool = models.BooleanField(
        editable=True,
        default=False,
        verbose_name="Документ загружен без файла",
    )
    payment_order_outcoming_logic = models.FileField(
        blank=True,
        null=True,
        upload_to=(
            f"uploads/deal_docs/payment_order_outcoming_logic/{datetime.today().year}/{datetime.today().month}/"
            + f"{datetime.today().day}/{datetime.today().hour}-{datetime.today().minute}-{datetime.today().second}/"
        ),
        verbose_name="Исходящее платежное поручение перевозчику",
    )
    invoice_for_additional_payment = models.FileField(
        blank=True,
        null=True,
        upload_to=(
            f"uploads/deal_docs/invoice_for_additional_payment/{datetime.today().year}/{datetime.today().month}/"
            + f"{datetime.today().day}/{datetime.today().hour}-{datetime.today().minute}-{datetime.today().second}/"
        ),
        verbose_name="Счет на доплату",
    )
    specification_seller = models.FileField(
        blank=True,
        null=True,
        upload_to=(
            f"uploads/deal_docs/specification_seller/{datetime.today().year}/{datetime.today().month}/"
            + f"{datetime.today().day}/{datetime.today().hour}-{datetime.today().minute}-{datetime.today().second}/"
        ),
        verbose_name="Спецификация от продавца",
    )
    account_to_seller = models.FileField(
        blank=True,
        null=True,
        upload_to=(
            f"uploads/deal_docs/account_to_seller/{datetime.today().year}/{datetime.today().month}/"
            + f"{datetime.today().day}/{datetime.today().hour}-{datetime.today().minute}-{datetime.today().second}/"
        ),
        verbose_name="Счет на оплату продавцу",
    )
    specification_buyer = models.FileField(
        blank=True,
        null=True,
        upload_to=(
            f"uploads/deal_docs/specification_buyer/{datetime.today().year}/{datetime.today().month}/"
            + f"{datetime.today().day}/{datetime.today().hour}-{datetime.today().minute}-{datetime.today().second}/"
        ),
        verbose_name="Спецификация от покупателя",
    )
    account_to_buyer = models.FileField(
        blank=True,
        null=True,
        upload_to=(
            f"uploads/deal_docs/account_to_buyer/{datetime.today().year}/{datetime.today().month}/"
            + f"{datetime.today().day}/{datetime.today().hour}-{datetime.today().minute}-{datetime.today().second}/"
        ),
        verbose_name="Счет на оплату покупателю",
    )
    application_contract_logic = models.FileField(
        blank=True,
        null=True,
        upload_to=(
            f"uploads/deal_docs/application_contract_logic/{datetime.today().year}/{datetime.today().month}/"
            + f"{datetime.today().day}/{datetime.today().hour}-{datetime.today().minute}-{datetime.today().second}/"
        ),
        verbose_name="Договор-заявка на транспорт",
    )
    procuratory_logic = models.FileField(
        blank=True,
        null=True,
        upload_to=(
            f"uploads/deal_docs/procuratory_logic/{datetime.today().year}/{datetime.today().month}/"
            + f"{datetime.today().day}/{datetime.today().hour}-{datetime.today().minute}-{datetime.today().second}/"
        ),
        verbose_name="Доверенность на транспорт при доставке от продавца",
    )
    account_to_logic = models.FileField(
        blank=True,
        null=True,
        upload_to=(
            f"uploads/deal_docs/account_to_logic/{datetime.today().year}/{datetime.today().month}/"
            + f"{datetime.today().day}/{datetime.today().hour}-{datetime.today().minute}-{datetime.today().second}/"
        ),
        verbose_name="Счет на транспорт",
    )
    UPD_incoming = models.FileField(
        blank=True,
        null=True,
        upload_to=(
            f"uploads/deal_docs/UPD_incoming/{datetime.today().year}/{datetime.today().month}/"
            + f"{datetime.today().day}/{datetime.today().hour}-{datetime.today().minute}-{datetime.today().second}/"
        ),
        verbose_name="Входящая УПД",
    )
    account_invoicing_from_seller = models.FileField(
        blank=True,
        null=True,
        upload_to=(
            f"uploads/deal_docs/account_invoicing_from_seller/{datetime.today().year}/{datetime.today().month}/"
            + f"{datetime.today().day}/{datetime.today().hour}-{datetime.today().minute}-{datetime.today().second}/"
        ),
        verbose_name="Счет-Фактура от продавца",
    )
    product_invoice_from_seller = models.FileField(
        blank=True,
        null=True,
        upload_to=(
            f"uploads/deal_docs/product_invoice_from_seller/{datetime.today().year}/{datetime.today().month}/"
            + f"{datetime.today().day}/{datetime.today().hour}-{datetime.today().minute}-{datetime.today().second}/"
        ),
        verbose_name="Товарная накладная от продавца",
    )
    UPD_outgoing = models.FileField(
        blank=True,
        null=True,
        upload_to=(
            f"uploads/deal_docs/UPD_outgoing/{datetime.today().year}/{datetime.today().month}/"
            + f"{datetime.today().day}/{datetime.today().hour}-{datetime.today().minute}-{datetime.today().second}/"
        ),
        verbose_name="Исходящая УПД",
    )
    UPD_outgoing_signed = models.FileField(
        blank=True,
        null=True,
        upload_to=(
            f"uploads/deal_docs/UPD_outgoing/{datetime.today().year}/{datetime.today().month}/"
            + f"{datetime.today().day}/{datetime.today().hour}-{datetime.today().minute}-{datetime.today().second}/"
        ),
        verbose_name="Исходящая УПД подписаная",
    )
    account_invoicing_from_buyer = models.FileField(
        blank=True,
        null=True,
        upload_to=(
            f"uploads/deal_docs/account_invoicing_from_buyer/{datetime.today().year}/{datetime.today().month}/"
            + f"{datetime.today().day}/{datetime.today().hour}-{datetime.today().minute}-{datetime.today().second}/"
        ),
        verbose_name="Счет-Фактура от покупателя",
    )
    product_invoice_from_buyer = models.FileField(
        blank=True,
        null=True,
        upload_to=(
            f"uploads/deal_docs/product_invoice_from_buyer/{datetime.today().year}/{datetime.today().month}/"
            + f"{datetime.today().day}/{datetime.today().hour}-{datetime.today().minute}-{datetime.today().second}/"
        ),
        verbose_name="Товарная накладная от покупателя",
    )
    veterinary_certificate_buyer = models.FileField(
        blank=True,
        null=True,
        upload_to=(
            f"uploads/deal_docs/veterinary_certificate_buyer/{datetime.today().year}/{datetime.today().month}/"
            + f"{datetime.today().day}/{datetime.today().hour}-{datetime.today().minute}-{datetime.today().second}/"
        ),
        verbose_name="Ветеринарное свидетельство от покупателя",
    )
    veterinary_certificate_seller = models.FileField(
        blank=True,
        null=True,
        upload_to=(
            f"uploads/deal_docs/veterinary_certificate_seller/{datetime.today().year}/{datetime.today().month}/"
            + f"{datetime.today().day}/{datetime.today().hour}-{datetime.today().minute}-{datetime.today().second}/"
        ),
        verbose_name="Ветеринарное свидетельство от продавца",
    )
    international_deal_CMR = models.FileField(
        blank=True,
        null=True,
        upload_to=(
            f"uploads/deal_docs/international_deal_CMR/{datetime.today().year}/{datetime.today().month}/"
            + f"{datetime.today().day}/{datetime.today().hour}-{datetime.today().minute}-{datetime.today().second}/"
        ),
        verbose_name="Международная сделка, ЦМР",
    )
    international_deal_TTN_seller = models.FileField(
        blank=True,
        null=True,
        upload_to=(
            f"uploads/deal_docs/international_deal_TTN/{datetime.today().year}/{datetime.today().month}/"
            + f"{datetime.today().day}/{datetime.today().hour}-{datetime.today().minute}-{datetime.today().second}/"
        ),
        verbose_name="Международная сделка, ТТН покупка",
    )
    international_deal_TTN_buyer = models.FileField(
        blank=True,
        null=True,
        upload_to=(
            f"uploads/deal_docs/international_deal_TTN/{datetime.today().year}/{datetime.today().month}/"
            + f"{datetime.today().day}/{datetime.today().hour}-{datetime.today().minute}-{datetime.today().second}/"
        ),
        verbose_name="Международная сделка, ТТН продажа",
    )
    UPD_logic = models.FileField(
        blank=True,
        null=True,
        upload_to=(
            f"uploads/deal_docs/UPD_logic/{datetime.today().year}/{datetime.today().month}/"
            + f"{datetime.today().day}/{datetime.today().hour}-{datetime.today().minute}-{datetime.today().second}/"
        ),
        verbose_name="Транспортная УПД",
    )
    account_invoicing_logic = models.FileField(
        blank=True,
        null=True,
        upload_to=(
            f"uploads/deal_docs/account_invoicing_logic/{datetime.today().year}/{datetime.today().month}/"
            + f"{datetime.today().day}/{datetime.today().hour}-{datetime.today().minute}-{datetime.today().second}/"
        ),
        verbose_name="Транспортная счет-фактура",
    )
    product_invoice_logic = models.FileField(
        blank=True,
        null=True,
        upload_to=(
            f"uploads/deal_docs/product_invoice_logic/{datetime.today().year}/{datetime.today().month}/"
            + f"{datetime.today().day}/{datetime.today().hour}-{datetime.today().minute}-{datetime.today().second}/"
        ),
        verbose_name="Транспортная товарная накладная",
    )
    buyer_penalty_preview = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        verbose_name="Данные основания платежа покупателя для smtp",
    )


class DocumentsOneCModel(models.Model):

    class Meta:
        abstract = True

    entry_docs_from_1c = models.JSONField(
        blank=True,
        default=dict,
        verbose_name="Доки из 1С",
    )
