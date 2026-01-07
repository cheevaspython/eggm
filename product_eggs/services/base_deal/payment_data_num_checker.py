from typing import Iterable, Literal

from product_eggs.models.documents import (
    DocumentsDealEggsModel,
)
from product_eggs.services.validationerror import custom_error


class PaymentConcatChecker:
    """
    1. get jsons (cash and no cash)
    2. search in jsons -> doc_id + payment_date
    """

    def __init__(
        self,
        doc: DocumentsDealEggsModel,
        val_data: dict,
    ):
        try:
            self.doc = doc
            self.payment_date = val_data["date"]
            self.payment_number = val_data["number"]
            self.pay_quantity = val_data["pay_quantity"]
            self.doc_type = val_data["doc_type"]
            self.cash = val_data["cash"]
            self.get_jsons()
            self.saved_book: dict[str, tuple] = {}
            self.hash_keys: list = []
        except KeyError:
            raise custom_error("key error in PaymentConcatChecker", 433)

    def get_jsons(self):
        self.json_bn: dict = self.doc.data_number_json
        self.json_cash: dict = self.doc.data_number_json_cash

    @staticmethod
    def get_concat_data(
        payment_date: str,
        payment_number: str,
        doc_type: str,
    ) -> str:
        return payment_date + payment_number + doc_type

    def parse_json(self, items: Iterable) -> None:
        for hash, value in items:
            if (
                value["doc_type"] == self.doc_type
                and value["number"] == self.payment_number
                and value["date"] == self.payment_date
            ):
                self.saved_book[
                    self.get_concat_data(
                        value["date"], value["number"], value["doc_type"]
                    )
                ] = value["pay_quantity"]
                self.hash_keys.append(hash)

    def add_concats_to_list(self) -> None:
        if self.cash:
            self.parse_json(list(self.json_cash.items()))
        else:
            self.parse_json(list(self.json_bn.items()))

    def compare(self) -> list["str"] | Literal["skip"] | None:
        self.add_concats_to_list()
        concat = self.get_concat_data(
            payment_date=self.payment_date,
            payment_number=self.payment_number,
            doc_type=self.doc_type,
        )
        if concat in self.saved_book.keys():
            if self.pay_quantity == self.saved_book[concat]:
                return "skip"
            else:
                return self.hash_keys
        return None
