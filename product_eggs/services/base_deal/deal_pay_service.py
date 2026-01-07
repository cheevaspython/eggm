import uuid
import logging
from datetime import datetime, timedelta

from django.core.exceptions import ObjectDoesNotExist
from django.db import transaction

from product_eggs.models.base_client import BuyerCardEggs, LogicCardEggs, SellerCardEggs
from product_eggs.models.base_deal import BaseDealEggsModel
from product_eggs.services.base_deal.deal_pay_compare import (
    compare_UPD_and_payments,
    compare_payment_and_inital_amount,
    sub_upd_amount_if_correct,
)
from product_eggs.services.data_class import PayOrderDataForSave
from product_eggs.services.validationerror import custom_error

logger = logging.getLogger("debug_log")


class DealPayOrderUPDservice:
    """
    Класс для работы с пятью основными платежными документами.
    Исходящие УПД и ПП и входящие УПД и ПП. Входящая может быть общей.
    Добавляет или погашает долг по сделке, по которой приходит платежный документ.
    Отправляет сообщение финансовому директору при успешной операции,
    в случае выявления ошибок, raise exception оператору, который вводит данные.
    """

    def __init__(
        self,
        data_detail: PayOrderDataForSave,
        current_deal: BaseDealEggsModel,
        pay_client: SellerCardEggs | BuyerCardEggs | LogicCardEggs,
        general_uuid: str = str(uuid.uuid4()),
    ):

        self.general_uuid = general_uuid
        self.data = data_detail
        self.deal = current_deal
        self.pay_client = pay_client
        self.delta = 0

    def try_to_create_payback_date_if_UPD_update(self) -> None:
        """
        Добавляет дату платежа по дате УПД.
        """
        DICT_UPD = {
            "UPD_incoming": self.add_payback_day_for_us,
            "account_invoicing_from_seller": self.add_payback_day_for_us,
            "UPD_outgoing": self.add_payback_day_for_buyer,
            "account_invoicing_from_buyer": self.add_payback_day_for_buyer,
        }
        try:
            if self.data.doc_type in DICT_UPD:
                DICT_UPD[self.data.doc_type](self.data.date)
        except ObjectDoesNotExist:
            pass

    def add_payback_day_for_us(self, date_incoming_UPD: str) -> None:
        """
        Добавляет дату платежа по дате УПД для Пилигрим.
        """
        if self.deal.postponement_pay_for_us:
            try:
                convert_date_UPD = datetime.strptime(
                    date_incoming_UPD, "%d/%m/%Y"
                ).date()
            except ValueError:
                try:
                    convert_date_UPD = datetime.strptime(
                        date_incoming_UPD, "%d.%m.%Y"
                    ).date()
                except ValueError:
                    raise custom_error(
                        "eroor convert date in DealPayOrderUPDservice", 433
                    )
            payback_day = convert_date_UPD + timedelta(
                days=self.deal.postponement_pay_for_us
            )
            self.deal.payback_day_for_us = payback_day
        else:
            try:
                convert_date_UPD = datetime.strptime(
                    date_incoming_UPD, "%d/%m/%Y"
                ).date()
            except ValueError:
                try:
                    convert_date_UPD = datetime.strptime(
                        date_incoming_UPD, "%d.%m.%Y"
                    ).date()
                except ValueError:
                    raise custom_error(
                        "eroor convert date in DealPayOrderUPDservice", 433
                    )
            self.deal.payback_day_for_us = convert_date_UPD

    def add_payback_day_for_buyer(self, date_outgoing_UPD: str) -> None:
        """
        Добавляет дату платежа по дате УПД для Покупателя.
        """
        if self.deal.postponement_pay_for_buyer:
            convert_date_UPD = datetime.strptime(date_outgoing_UPD, "%d/%m/%Y").date()
            payback_day = convert_date_UPD + timedelta(
                days=self.deal.postponement_pay_for_buyer
            )
            self.deal.payback_day_for_buyer = payback_day
        else:
            convert_date_UPD = datetime.strptime(date_outgoing_UPD, "%d/%m/%Y").date()
            self.deal.payback_day_for_buyer = convert_date_UPD

    @transaction.atomic
    def add_or_replay_deal_debt(self) -> float:
        """
        Обрабатывает вводимые данные.
        """
        match self.data.doc_type:
            case (
                "UPD_incoming"
                | "UPD_outgoing"
                | "UPD_logic"
                | "account_invoicing_logic"
                | "logic_act"
                | "account_invoicing_from_seller"
                | "account_invoicing_from_buyer"
            ):
                if isinstance(
                    self.pay_client, SellerCardEggs | BuyerCardEggs | LogicCardEggs
                ):
                    # TODO
                    self.correct_upd()
                    self.correct_deal_fields()  # !add log old data
                    self.deal = compare_UPD_and_payments(
                        instance=self.deal,
                        client=self.pay_client,
                        data_for_save=self.data,
                        general_uuid=self.general_uuid,
                    )
                    # TODO update fields deal if self.data.deal_fields_update
                return self.delta

            case "application_contract_logic":
                self.correct_upd()
                self.deal.delivery_cost = self.data.pay_quantity
                # TODO add logic to change paybackday logic
                self.deal.payback_day_for_us_logic = self.deal.delivery_date_to_buyer
                self.deal.logic_our_debt_for_app_contract = self.data.pay_quantity
                if self.deal.logic_our_pay_amount and not self.deal.logic_our_debt_UPD:
                    self.deal.logic_our_pay_amount = self.data.pay_quantity  # TEST
                return self.delta

            case (
                "payment_order_outcoming_logic"
                | "payment_order_outcoming"
                | "payment_order_incoming"
                | "tail_payment"
                | "multi_pay_order"
            ):
                if isinstance(
                    self.pay_client, SellerCardEggs | BuyerCardEggs | LogicCardEggs
                ):
                    # 1. posmotret est li pp s takim nomerom
                    # payments_corrector(self.deal, self.pay_client, self.data)
                    self.deal, delta = compare_payment_and_inital_amount(
                        instance=self.deal,
                        client=self.pay_client,
                        data_for_save=self.data,
                        general_uuid=self.general_uuid,
                    )
                    # need to return delta!
                    self.delta = delta
                return self.delta
            case _:
                logger.debug("field error in pay services, in type of tmp_json")
                return self.delta

    def correct_upd(self) -> None:
        if self.data.correct:
            self.deal = sub_upd_amount_if_correct(
                self.deal,
                self.pay_client,
                self.data,
            )

    def correct_deal_fields(self):
        if len(self.data.correct_fields) and self.deal:
            deal_exepted_fields = [
                "cB_white",
                "cB_cream",
                "cB_brown",
                "seller_cB_white_cost",
                "seller_cB_cream_cost",
                "seller_cB_brown_cost",
                "buyer_cB_white_cost",
                "buyer_cB_cream_cost",
                "buyer_cB_brown_cost",
                "c0_white",
                "c0_cream",
                "c0_brown",
                "seller_c0_white_cost",
                "seller_c0_cream_cost",
                "seller_c0_brown_cost",
                "buyer_c0_white_cost",
                "buyer_c0_cream_cost",
                "buyer_c0_brown_cost",
                "c1_white",
                "c1_cream",
                "c1_brown",
                "seller_c1_white_cost",
                "seller_c1_cream_cost",
                "seller_c1_brown_cost",
                "buyer_c1_white_cost",
                "buyer_c1_cream_cost",
                "buyer_c1_brown_cost",
                "c2_white",
                "c2_cream",
                "c2_brown",
                "seller_c2_white_cost",
                "seller_c2_cream_cost",
                "seller_c2_brown_cost",
                "buyer_c2_white_cost",
                "buyer_c2_cream_cost",
                "buyer_c2_brown_cost",
                "c3_white",
                "c3_cream",
                "c3_brown",
                "seller_c3_white_cost",
                "seller_c3_cream_cost",
                "seller_c3_brown_cost",
                "buyer_c3_white_cost",
                "buyer_c3_cream_cost",
                "buyer_c3_brown_cost",
                "dirt",
                "buyer_dirt_cost",
                "seller_dirt_cost",
                "dirt_nasechka",
                "buyer_dirt_nasechka_cost",
                "seller_dirt_nasechka_cost",
            ]
            for field_key, field_data in self.data.correct_fields.items():
                if field_key in deal_exepted_fields:
                    self.deal.__dict__[field_key] = field_data
                else:
                    raise custom_error(
                        f"correct deal №{self.deal.pk} fields (UPD) error, field not in deal_update_fields keys",
                        433,
                    )
