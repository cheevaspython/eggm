from django.core.exceptions import ObjectDoesNotExist
from django.db.models import QuerySet

from product_eggs.models.documents import (
    DocumentsContractEggsModel, DocumentsDealEggsModel
)
from product_eggs.services.validationerror import custom_error


class GetDocumentsLink():
    """
    Парсит pk и возвращает link
    """
    docs_deal_titles = (
        'payment_order_incoming', 'payment_order_outcoming',
        'specification_seller', 'account_to_seller', 'specification_buyer',
        'account_to_buyer', 'application_contract_logic', 'account_to_logic',
        'UPD_incoming', 'account_invoicing_from_seller', 'product_invoice_from_seller',
        'UPD_outgoing', 'account_invoicing_from_buyer', 'product_invoice_from_buyer',
        'veterinary_certificate_buyer', 'veterinary_certificate_seller',
        'international_deal_CMR', 'international_deal_TTN_seller', 'UPD_logic',
        'account_invoicing_logic', 'product_invoice_logic', 'payment_order_outcoming_logic',
        'UPD_outgoing_signed', 'international_deal_TTN_buyer', 'contract',
        'procuratory_logic', 'invoice_for_additional_payment',
        'logic_act', 'logic_invoice', 'logic_torg12', 'seller_torg12',
    )
    docs_contract_titles = ('contract')

    def __init__(self, pk_data: str):
        self.parce_pk_data = pk_data.replace('-', ' ').split()
        try:
            self.pk = int(self.parce_pk_data[0])
            self.title = self.parce_pk_data[1]
        except ValueError as e:
            raise custom_error(
                f'Wrong pk_data in DownloadDocumentsLink {e}', 433)

    def _get_doc_contract_instance(self) -> QuerySet[DocumentsContractEggsModel]:
        """
        Получает модель документов client.
        """
        try:
            if self.title in self.docs_contract_titles:
                return DocumentsContractEggsModel.objects.filter(pk=self.pk)
            else:
                raise custom_error('Wrong title in DownloadDocumentsLink', 433)
        except (ValueError, ObjectDoesNotExist) as e:
            raise custom_error(
                f'Wrong titile for model in download pk {e}', 433)

    def _get_doc_deal_instance(self) -> QuerySet[DocumentsDealEggsModel]:
        """
        Получает модель документов Deal.
        """
        try:
            if self.title in self.docs_deal_titles:
                return DocumentsDealEggsModel.objects.filter(pk=self.pk)
            else:
                raise custom_error('Wrong title in DownloadDocumentsLink', 433)
        except (ValueError, ObjectDoesNotExist) as e:
            raise custom_error(
                f'Wrong titile for model in download pk {e}', 433)

    def get_file_link(self):
        """
        Сверяет строчные данные и возвращает линк.
        """
        doc_qry = self._get_doc_deal_instance()
        if doc_qry.exists():
            return doc_qry.values(self.title).first()
        else:
            raise custom_error("error in GetDocumentsLink", 433)
