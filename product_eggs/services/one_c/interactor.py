from dataclasses import asdict
import uuid
from typing import Literal, OrderedDict
from datetime import datetime

from django.db import transaction
from rest_framework.exceptions import status
from rest_framework.response import Response

from product_eggs.models.balance import BalanceBaseClientEggs
from product_eggs.models.base_client import BuyerCardEggs, LogicCardEggs, SellerCardEggs
from product_eggs.models.base_deal import BaseDealEggsModel
from product_eggs.models.documents import DocumentsDealEggsModel
from product_eggs.services.balance import get_cur_balance
from product_eggs.services.base_deal.payment_data_num_checker import (
    PaymentConcatChecker,
)
from product_eggs.services.data_class.data_class import TailDataForJsonSave
from product_eggs.services.data_class.data_class_documents import (
    PrePayOrderDataForSaveMulti,
)
from product_eggs.services.documents.docs_deleter import JsonDataDeleter
from product_eggs.services.documents.documents_contract_finder import (
    DocContractJsonsFinder,
)
from product_eggs.services.get_anything.try_to_get_models import get_client_for_inn
from product_eggs.services.one_c.errors import (
    BaseDealGetError,
    CashTmpAndDealError,
    CheckValDataContractError,
    ClientDocContractError,
    DataParseCashError,
    DataParseError,
    DataParseTailError,
    DataParseUPDcashError,
    DataParserGetBalanceError,
    DealEntityError,
    DocDealError,
    DocDealFlagError,
    GetClientError,
    OneCNumError,
    TmpJsonDocTypeError,
)
from product_eggs.services.one_c.get_doccontract import get_doc_contract
from product_eggs.services.tails.tails import create_tail_model_to_balance
from product_eggs.services.validation.check_validated_data import (
    check_val_data_contract_multy_pay_1c,
    check_validated_data_for_tmp_json,
)
from users.models import CustomUser

PAYMENT_TYPES = ["payment_order_incoming", "payment_order_outcoming"]
UPD_SELL_TYPE = "UPD_outgoing"
PAYMENT_TO_TAIL = "multi_pay_order"


class OneCInteractor:
    """
    single:
        1. create datalcass
        2. get user
        3. get instance
        4. start vla_data

        ----

        for payments:

        1. get doc
        2. data+number -> check in doc json (if pay_amount == pay_amount, data+num == data+num)
        3. else replase payment:
        - transaction:
            a. del old
            b. add new
        4. response on 2,3 => 200
    """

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
            match self.validated_data["tmp_json"]["doc_type"]:
                case "UPD_incoming":
                    try:
                        self.validated_data["tmp_json"]["number"] = "-".join(
                            self.validated_data["tmp_json"]["number"].split("-")[1:]
                        )
                        self.validated_data["tmp_json"]["from_oneC"] = True
                        self.validated_data["tmp_json"]["cash"] = False
                        self.validated_data["tmp_json"]["entity"] = self.deal.entity.inn
                    except (
                        AttributeError,
                        KeyError,
                    ):
                        raise DataParseError()
                case "UPD_outgoing":
                    try:
                        self.validated_data["tmp_json"]["number"] = "-".join(
                            self.validated_data["tmp_json"]["number"].split("-")[1:]
                        )
                        self.validated_data["tmp_json"]["from_oneC"] = True
                        self.validated_data["tmp_json"]["cash"] = self.deal.cash
                        self.validated_data["tmp_json"]["entity"] = self.deal.entity.inn
                    except (
                        AttributeError,
                        KeyError,
                    ):
                        raise DataParseError()
                case "payment_order_incoming" | "payment_order_outcoming":
                    try:
                        self.validated_data["tmp_json"]["number"] = "-".join(
                            self.validated_data["tmp_json"]["number"].split("-")[1:]
                        )
                        self.validated_data["tmp_json"]["from_oneC"] = True
                        self.validated_data["tmp_json"]["force"] = True
                        self.validated_data["tmp_json"]["entity"] = self.deal.entity.inn
                    except (
                        AttributeError,
                        KeyError,
                    ):
                        raise DataParseError()
                case _:
                    raise DataParseError()
        else:
            raise DealEntityError()

    def _payment_order_outcoming_bool_to_true(self):
        if self.deal.documents:
            try:
                self.deal.documents.payment_order_outcoming_bool = True
                self.deal.documents.save()
            except (
                AttributeError,
                KeyError,
            ):
                raise DocDealFlagError()
        else:
            raise DocDealError()

    def _check_tmp_doc_type_for_payments(self) -> bool:
        try:
            if self.validated_data["tmp_json"]["doc_type"] in PAYMENT_TYPES:
                if (
                    self.validated_data["tmp_json"]["doc_type"]
                    == "payment_order_outcoming"
                ):
                    self._payment_order_outcoming_bool_to_true()
                return True
        except (
            AttributeError,
            KeyError,
        ):
            raise DataParseError()
        return False

    def _check_tmp_doc_type_for_incoming_upd_and_cash(self) -> bool:
        try:
            if (
                self.validated_data["tmp_json"]["doc_type"] == UPD_SELL_TYPE
                and self.validated_data["tmp_json"]["cash"]
                and self.deal.subtruct_delivery
                and not self.deal.delivery_by_seller
                and not self.deal.delivery_by_buyer
            ):
                return True
        except (
            AttributeError,
            KeyError,
        ):
            raise DataParseUPDcashError()
        return False

    def _subtract_delivery_from_pay_quantity(self) -> None:
        try:
            updated_pay_quantity = (
                float(self.validated_data["tmp_json"]["pay_quantity"])
                - self.deal.delivery_cost
            )
            self.validated_data["tmp_json"]["pay_quantity"] = str(updated_pay_quantity)
        except (
            AttributeError,
            KeyError,
        ):
            raise DataParseUPDcashError()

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

    def _start_check_val_data(self) -> None:
        check_validated_data_for_tmp_json(
            self.validated_data,
            self.deal_doc,
            self.user,
        )

    def _mark_deal_as_upd_updated(self) -> None:
        if doc_type := self.validated_data["tmp_json"].get("doc_type", None):
            updated_deal = BaseDealEggsModel.objects.get(pk=self.deal.pk)
            match doc_type:
                case "UPD_outgoing":
                    if not updated_deal.upd_outgoing_1c:
                        updated_deal.upd_outgoing_1c = True
                        updated_deal.save()
                case "UPD_incoming":
                    if not updated_deal.upd_incoming_1c:
                        updated_deal.upd_incoming_1c = True
                        updated_deal.save()
                case _:
                    pass

    def _tail_update(self, client_balance: BalanceBaseClientEggs) -> Response:
        """ """
        try:
            match self.validated_data["tmp_json"]["cash"]:
                case True:
                    if not client_balance.tails:
                        client_balance.tails = create_tail_model_to_balance()
                        client_balance.save()
                    client_balance.tails.current_tail_form_two += round(
                        float(self.validated_data["tmp_json"]["pay_quantity"]), 2
                    )
                    client_balance.tails.active_tails_form_two += 1
                    client_balance.tails.data_number_json_cash.update(
                        {
                            str(datetime.today())[:-7]
                            + " , "
                            + str(uuid.uuid4()): asdict(self._convert_data_for_tail())
                        }
                    )
                    client_balance.tails.save()
                    return Response(status=status.HTTP_200_OK)
                case False:
                    if not client_balance.tails:
                        client_balance.tails = create_tail_model_to_balance()
                        client_balance.save()
                    client_balance.tails.current_tail_form_one += round(
                        float(self.validated_data["tmp_json"]["pay_quantity"]), 2
                    )
                    client_balance.tails.active_tails_form_one += 1
                    client_balance.tails.data_number_json.update(
                        {
                            str(datetime.today())[:-7]
                            + " , "
                            + str(uuid.uuid4()): asdict(self._convert_data_for_tail())
                        }
                    )
                    client_balance.tails.save()
                    return Response(status=status.HTTP_200_OK)
                case _:
                    raise DataParseCashError()
        except (
            AttributeError,
            KeyError,
        ):
            raise DataParseCashError()

    def _convert_data_for_tail(self) -> TailDataForJsonSave:
        try:
            save_data = TailDataForJsonSave(
                user=self.user.pk,
                date=self.validated_data["tmp_json"]["date"],
                number=self.validated_data["tmp_json"]["number"],
                pay_quantity=self.validated_data["tmp_json"]["pay_quantity"],
                entity=self.validated_data["tmp_json"]["entity"],
            )
            return save_data
        except (
            AttributeError,
            KeyError,
        ):
            raise DataParseTailError()

    def _check_data_for_tail(self) -> bool:
        try:
            if self.validated_data["tmp_json"]["doc_type"] == PAYMENT_TO_TAIL:
                return True
        except (
            AttributeError,
            KeyError,
        ):
            raise DataParseTailError()
        return False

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

    def check_cash_tmp_and_deal(self) -> None:
        if (
            self.validated_data["tmp_json"]["client_type"] == "buyer"
            and self.validated_data["tmp_json"]["cash"]
        ):
            if not self.deal.cash:
                raise CashTmpAndDealError(self.deal.pk)

    @transaction.atomic
    def single_sync(self) -> Response:
        self._check_id_1c()

        # if pay -> client balance only
        if self._check_data_for_tail():
            client_balance = self._get_client_balance(
                client=self._get_client(),
            )
            return self._tail_update(client_balance=client_balance)

        self._map_deal_and_docs()
        self._update_val_data()

        # if pay -> any payment
        if self._check_tmp_doc_type_for_payments():
            self._start_concat_checker_and_delete()

        self._start_check_val_data()
        self._mark_deal_as_upd_updated()
        return Response(status=status.HTTP_200_OK)

    def _get_client(self) -> SellerCardEggs | BuyerCardEggs | LogicCardEggs:
        try:
            inn = self.validated_data["tmp_json"]["inn"]
            client_type = self.validated_data["tmp_json"]["client_type"]
        except (
            AttributeError,
            KeyError,
        ):
            raise DataParseError()
        if inn and client_type:
            if client := get_client_for_inn(
                entry_inn=inn,
                client_type=client_type,
            ):
                return client
        raise GetClientError()

    def _update_val_data_multi(self) -> None:
        self.validated_data["tmp_json"]["from_oneC"] = True
        self.validated_data["tmp_json"]["entity"] = "5612163931"

    def _check_multi_doc_type(
        self,
        client: SellerCardEggs | BuyerCardEggs | LogicCardEggs,
    ) -> None:
        if not (
            self.validated_data["tmp_json"]["doc_type"] == "multi_pay_order"
            and client.documents_contract
        ):
            raise TmpJsonDocTypeError()

    def _get_prepay_data(self) -> PrePayOrderDataForSaveMulti:
        tail_form_one, tail_form_two = None, None

        try:
            if self.validated_data["tmp_json"]["cash"]:
                tail_form_two = self.validated_data["tmp_json"]["pay_quantity"]
            else:
                tail_form_one = self.validated_data["tmp_json"]["pay_quantity"]
            pre_pay_data_multi = PrePayOrderDataForSaveMulti(
                date=self.validated_data["tmp_json"]["date"],
                number=self.validated_data["tmp_json"]["number"],
                inn=self.validated_data["tmp_json"]["inn"],
                total_amount=self.validated_data["tmp_json"]["pay_quantity"],
                tail_form_one=tail_form_one,
                tail_form_two=tail_form_two,
                other_pays=[],
                doc_type=self.validated_data["tmp_json"]["doc_type"],
                client_type=self.validated_data["tmp_json"]["client_type"],
                entity=self.validated_data["tmp_json"]["entity"],
                cash=self.validated_data["tmp_json"]["cash"],
            )
        except (
            AttributeError,
            KeyError,
        ):
            raise DataParseError()

        return pre_pay_data_multi

    def _check_val_data_contract_multy_pay_1c(
        self,
        pre_pay_data_multi: PrePayOrderDataForSaveMulti,
        client: SellerCardEggs | BuyerCardEggs | LogicCardEggs,
    ) -> Response:
        if client.documents_contract:
            if check_val_data_contract_multy_pay_1c(
                multi_data=pre_pay_data_multi,
                instance=client.documents_contract,
                user=self.user,
            ):
                return Response(status=status.HTTP_200_OK)
            else:
                raise CheckValDataContractError()
        else:
            raise ClientDocContractError()

    @transaction.atomic
    def mutli_sync(self) -> Response:
        client = self._get_client()
        self._update_val_data_multi()
        self._check_multi_doc_type(client)
        pre_pay_data_multi = self._get_prepay_data()
        return self._check_val_data_contract_multy_pay_1c(
            pre_pay_data_multi=pre_pay_data_multi,
            client=client,
        )
