import uuid
from typing import Literal, OrderedDict

from django.db import transaction

from product_eggs.models.balance import BalanceBaseClientEggs
from product_eggs.models.base_client import BuyerCardEggs, LogicCardEggs, SellerCardEggs
from product_eggs.models.base_deal import BaseDealEggsModel
from product_eggs.models.documents import DocumentsDealEggsModel
from product_eggs.services.balance import get_cur_balance
from product_eggs.services.base_deal.payment_data_num_checker import (
    PaymentConcatChecker,
)
from product_eggs.services.documents.docs_deleter import JsonDataDeleter
from product_eggs.services.documents.documents_contract_finder import (
    DocContractJsonsFinder,
)
from product_eggs.services.one_c.errors import (
    BaseDealGetError,
    DataParseError,
    DataParserGetBalanceError,
    DealEntityError,
    DocDealError,
    OneCNumError,
)
from product_eggs.services.one_c.get_doccontract import get_doc_contract
from users.models import CustomUser

PAYMENT_TYPES = ["payment_order_incoming", "payment_order_outcoming"]


class OneCDeleteInteractor:
    """ """

    def __init__(
        self,
        validated_data: OrderedDict,
        user: CustomUser,
    ):
        self.validated_data = validated_data
        self.user = user

    def _map_deal_and_docs(self) -> None:
        self.deal = self._get_deal()
        self.deal_doc = self._get_deal_doc()
        self.doc_contract = get_doc_contract(
            validated_data=self.validated_data,
            deal=self.deal,
        )

    def _check_id_1c(self) -> None:
        if self.validated_data.get("id_from_1c") == "":
            raise OneCNumError()

    def _get_deal(self) -> BaseDealEggsModel:
        deals = BaseDealEggsModel.objects.filter(
            id_from_1c=self.validated_data.get("id_from_1c"),
            year_from_1c=self.validated_data.get("year_from_1c"),
        )
        deal = deals.first()
        if isinstance(deal, BaseDealEggsModel):
            return deal
        raise BaseDealGetError()

    def _get_deal_doc(self) -> DocumentsDealEggsModel:
        docs = self.deal.documents
        if docs:
            return docs
        else:
            raise DocDealError()

    def _update_val_data(self) -> None:
        if self.deal.entity:
            try:
                self.validated_data["tmp_json"]["number"] = "-".join(
                    self.validated_data["tmp_json"]["number"].split("-")[1:]
                )
                self.validated_data["tmp_json"]["cash"] = self.deal.cash
                self.validated_data["tmp_json"]["from_oneC"] = True
                self.validated_data["tmp_json"]["entity"] = self.deal.entity.inn
            except (
                AttributeError,
                KeyError,
            ):
                raise DataParseError()
        else:
            raise DealEntityError()

    def _check_tmp_doc_type_for_payments(self) -> bool:
        try:
            if self.validated_data["tmp_json"]["doc_type"] in PAYMENT_TYPES:
                return True
        except (
            AttributeError,
            KeyError,
        ):
            raise DataParseError()
        return False

    def _get_hash_keys(self) -> list["str"] | Literal["skip"] | None:
        check_srv = PaymentConcatChecker(
            self.deal_doc,
            self.validated_data["tmp_json"],
        )
        if hash_keys := check_srv.compare():
            return hash_keys

    def _start_doc_contract_finder(self) -> list[str]:
        """
        if hash key -> search in doc_contract (for deal number, => after deleter)
        Document Contract (jsons) finder
        """
        try:
            hash_doc_contract = DocContractJsonsFinder(
                deal=self.deal,
                date=self.validated_data["tmp_json"]["date"],
                number=self.validated_data["tmp_json"]["number"],
                cash=self.validated_data["tmp_json"]["cash"],
                doc_type=self.validated_data["tmp_json"]["doc_type"],
                doc_contract=self.doc_contract,
            ).main()
            return hash_doc_contract
        except (
            AttributeError,
            KeyError,
        ):
            raise DataParseError()

    def _start_deleter(self, hash_doc_contract: list[str]) -> None:
        for hash_key in hash_doc_contract:
            ordered_dict = OrderedDict(
                [
                    ("json_key", hash_key),
                    (
                        "cash",
                        self.validated_data["tmp_json"]["cash"],
                    ),
                    (
                        "client_type",
                        self.validated_data["tmp_json"]["client_type"],
                    ),
                ]
            )
            cancel_user = self.user
            deleter = JsonDataDeleter(
                ordered_dict,
                self.doc_contract.pk,
                cancel_user,
            )
            deleter.main()

    def _start_concat_checker_and_delete(self) -> None:
        if hash_keys := self._get_hash_keys():
            if isinstance(hash_keys, str) and hash_keys == Literal["skip"]:
                return
            else:
                hash_doc_contract = self._start_doc_contract_finder()
                self._start_deleter(hash_doc_contract=hash_doc_contract)

    def _get_client_balance(
        self,
        client: SellerCardEggs | BuyerCardEggs | LogicCardEggs,
    ) -> BalanceBaseClientEggs:
        try:
            entity = self.validated_data["tmp_json"]["entity"]
            client_balance = get_cur_balance(
                entity=entity,
                client=client,
            )
            return client_balance
        except (
            AttributeError,
            KeyError,
        ):
            raise DataParserGetBalanceError()

    # @transaction.atomic
    def single_delete(self) -> None:
        self._check_id_1c()
        self._map_deal_and_docs()
        self._update_val_data()

        # if pay -> any payment
        if self._check_tmp_doc_type_for_payments():
            self._start_concat_checker_and_delete()
