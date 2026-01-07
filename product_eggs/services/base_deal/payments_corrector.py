from product_eggs.models.base_client import BuyerCardEggs, LogicCardEggs, SellerCardEggs
from product_eggs.models.base_deal import BaseDealEggsModel
from product_eggs.services.data_class.data_class_documents import PayOrderDataForSave
from product_eggs.services.documents.docs_deleter import DeleteJson


class OneCEntryDataTreatment():

    def __init__(self, entry_data: ...):
        ...  # TODO


class PaymentCorrectorService():
    """
    Сервис для обработки пп
    проверяет есть ли в базе пп с таким номером
    может удалить или заменить его

    gde moget bil pp
    deleter est, vhod dannie -> hash_key + docs_pk + user(who cancel)
    nujno: key + docs_pk
    data +
    deal -> search for 1c key
    pay_client -> search inn
    1.
    2.
    3.
    4.
    """

    def __init__(self,
                 data_detail: PayOrderDataForSave,
                 current_deal: BaseDealEggsModel,
                 pay_client: SellerCardEggs | BuyerCardEggs | LogicCardEggs
                 ):
        self.data = data_detail
        self.deal = current_deal
        self.client = pay_client

    def find_payment(self):
        ...

    def delete(self):
        ...
        # DeleteJson()
