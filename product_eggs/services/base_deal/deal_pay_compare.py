import uuid
import logging
from datetime import datetime
from dataclasses import asdict

from product_eggs.models.base_client import BuyerCardEggs, LogicCardEggs, SellerCardEggs
from product_eggs.models.base_deal import BaseDealEggsModel
from product_eggs.services.balance import get_cur_balance
from product_eggs.services.base_deal.deal_messages_payment import (
    construct_error_text,
    delta_compare_and_send_message,
    delta_UPD_send_message,
)
from product_eggs.services.data_class.data_class_documents import PayOrderDataForSave
from product_eggs.services.tails.tails import create_tail_model_to_balance
from product_eggs.services.validationerror import custom_error

# from users.models import CustomUser

logger = logging.getLogger("debug_log")


def compare_payment_and_inital_amount(
    instance: BaseDealEggsModel,
    client: BuyerCardEggs | SellerCardEggs | LogicCardEggs,
    data_for_save: PayOrderDataForSave,
    general_uuid: str = str(uuid.uuid4()),
) -> tuple[BaseDealEggsModel, float]:
    """
    Сравнивает платежку и сумму сделки или УПД.
    Возвращает Измененную модель или ошибку.
    """
    pay_dict = {
        "SellerCardEggs": "deal_our_pay_amount",
        "BuyerCardEggs": "deal_buyer_pay_amount",
        "LogicCardEggs": "logic_our_pay_amount",
    }
    UPD_dict = {
        "SellerCardEggs": "deal_our_debt_UPD",
        "BuyerCardEggs": "deal_buyer_debt_UPD",
        "LogicCardEggs": "logic_our_debt_UPD",
    }
    text_client_dict = {
        "SellerCardEggs": ("по входящей УПД", "продавцом", "закупки"),
        "BuyerCardEggs": ("по исходящей УПД", "покупателем", "продажи"),
        "LogicCardEggs": ("перевозки", "перевозчиком", "перевозки"),
    }

    data_for_save_asdict = asdict(data_for_save)
    data_for_save_asdict.pop("force", None)

    if instance.entity:
        cur_balance = get_cur_balance(instance.entity, client)
    else:
        raise custom_error(
            f"base deal: {instance.pk} field entity -> None! pay error", 433
        )

    if instance.__dict__[UPD_dict[client.__class__.__name__]]:
        # если УПД уже загружена
        delta = (
            abs(instance.__dict__[pay_dict[client.__class__.__name__]])
            - data_for_save.pay_quantity
        )

        if delta < 0:
            if data_for_save["force"]:
                if not cur_balance.tails:
                    cur_balance.tails = create_tail_model_to_balance()
                    cur_balance.save()

                instance.__dict__[pay_dict[client.__class__.__name__]] = 0
                if instance.cash and isinstance(client, BuyerCardEggs):
                    cur_balance.tails.current_tail_form_two += abs(delta)
                    cur_balance.tails.active_tails_form_two += 1
                    data_for_save_asdict["pay_quantity"] = abs(delta)
                    cur_balance.tails.data_number_json_cash.update(
                        {general_uuid: data_for_save_asdict}
                    )
                    cur_balance.tails.save()
                    delta_compare_and_send_message(
                        delta,
                        client,
                        instance,
                        text_client_dict[client.__class__.__name__][1],
                        data_for_save.pay_quantity,
                        entity=data_for_save.entity,
                    )
                    return instance, delta
                if instance.delivery_form_payment == 3 and isinstance(
                    client, LogicCardEggs
                ):
                    cur_balance.tails.current_tail_form_two += abs(delta)
                    cur_balance.tails.active_tails_form_two += 1
                    data_for_save_asdict["pay_quantity"] = abs(delta)
                    cur_balance.tails.data_number_json_cash.update(
                        {general_uuid: data_for_save_asdict}
                    )
                    cur_balance.tails.save()
                    delta_compare_and_send_message(
                        delta,
                        client,
                        instance,
                        text_client_dict[client.__class__.__name__][1],
                        data_for_save.pay_quantity,
                        entity=data_for_save.entity,
                    )
                    return instance, delta
                else:
                    cur_balance.tails.current_tail_form_one += abs(delta)
                    cur_balance.tails.active_tails_form_one += 1
                    data_for_save_asdict["pay_quantity"] = abs(delta)
                    cur_balance.tails.data_number_json.update(
                        {general_uuid: data_for_save_asdict}
                    )
                    cur_balance.tails.save()
                    delta_compare_and_send_message(
                        delta,
                        client,
                        instance,
                        text_client_dict[client.__class__.__name__][1],
                        data_for_save.pay_quantity,
                        entity=data_for_save.entity,
                    )
                    return instance, delta
            else:
                raise custom_error(
                    construct_error_text(
                        instance.pk,
                        text_client_dict[client.__class__.__name__][0],
                        instance.__dict__[UPD_dict[client.__class__.__name__]],
                        data_for_save.pay_quantity,
                        (
                            instance.__dict__[UPD_dict[client.__class__.__name__]]
                            - abs(
                                instance.__dict__[pay_dict[client.__class__.__name__]]
                            )
                        ),
                        round(delta, 2),
                        data_for_save.entity,
                    ),
                    434,
                )
        else:
            delta_compare_and_send_message(
                delta,
                client,
                instance,
                text_client_dict[client.__class__.__name__][1],
                data_for_save.pay_quantity,
                entity=data_for_save.entity,
            )
            instance.__dict__[
                pay_dict[client.__class__.__name__]
            ] += data_for_save.pay_quantity
            return instance, 0
    else:
        # если УПД не загружена, сравнение с суммой продукции (или примерной ценой доставки)
        # за вычетом пп
        if isinstance(client, SellerCardEggs):
            inital_payments_amount = (
                instance.cB_white * instance.seller_cB_white_cost
                + instance.cB_cream * instance.seller_cB_cream_cost
                + instance.cB_brown * instance.seller_cB_brown_cost
                + instance.c0_white * instance.seller_c0_white_cost
                + instance.c0_cream * instance.seller_c0_cream_cost
                + instance.c0_brown * instance.seller_c0_brown_cost
                + instance.c1_white * instance.seller_c1_white_cost
                + instance.c1_cream * instance.seller_c1_cream_cost
                + instance.c1_brown * instance.seller_c1_brown_cost
                + instance.c2_white * instance.seller_c2_white_cost
                + instance.c2_cream * instance.seller_c2_cream_cost
                + instance.c2_brown * instance.seller_c2_brown_cost
                + instance.c3_white * instance.seller_c3_white_cost
                + instance.c3_cream * instance.seller_c3_cream_cost
                + instance.c3_brown * instance.seller_c3_brown_cost
                + instance.dirt * instance.seller_dirt_cost
                + instance.dirt_nasechka * instance.seller_dirt_nasechka_cost
            )
        elif isinstance(client, BuyerCardEggs):
            inital_payments_amount = (
                instance.cB_white * instance.buyer_cB_white_cost
                + instance.cB_cream * instance.buyer_cB_cream_cost
                + instance.cB_brown * instance.buyer_cB_brown_cost
                + instance.c0_white * instance.buyer_c0_white_cost
                + instance.c0_cream * instance.buyer_c0_cream_cost
                + instance.c0_brown * instance.buyer_c0_brown_cost
                + instance.c1_white * instance.buyer_c1_white_cost
                + instance.c1_cream * instance.buyer_c1_cream_cost
                + instance.c1_brown * instance.buyer_c1_brown_cost
                + instance.c2_white * instance.buyer_c2_white_cost
                + instance.c2_cream * instance.buyer_c2_cream_cost
                + instance.c2_brown * instance.buyer_c2_brown_cost
                + instance.c3_white * instance.buyer_c3_white_cost
                + instance.c3_cream * instance.buyer_c3_cream_cost
                + instance.c3_brown * instance.buyer_c3_brown_cost
                + instance.dirt * instance.buyer_dirt_cost
                + instance.dirt_nasechka * instance.buyer_dirt_nasechka_cost
            )
        else:
            logger.debug("pay_service_wrong_inn_client, inital_amount = 0")
            inital_payments_amount = 0

        # delta for buyer and seller
        payments_sub = inital_payments_amount - abs(
            instance.__dict__[pay_dict[client.__class__.__name__]]
        )
        delta = payments_sub - data_for_save.pay_quantity

        # delta for logic
        if isinstance(client, LogicCardEggs):
            delta = abs(instance.logic_our_pay_amount) - data_for_save.pay_quantity

        if delta < 0:
            if data_for_save["force"]:

                if not cur_balance.tails:
                    cur_balance.tails = create_tail_model_to_balance()
                    cur_balance.save()

                instance.__dict__[pay_dict[client.__class__.__name__]] = (
                    inital_payments_amount
                )
                if instance.cash and isinstance(client, BuyerCardEggs):
                    cur_balance.tails.current_tail_form_two += abs(delta)
                    cur_balance.tails.active_tails_form_two += 1
                    data_for_save_asdict["pay_quantity"] = abs(delta)
                    cur_balance.tails.data_number_json_cash.update(
                        {general_uuid: data_for_save_asdict}
                    )
                    cur_balance.tails.save()
                    delta_compare_and_send_message(
                        delta,
                        client,
                        instance,
                        text_client_dict[client.__class__.__name__][1],
                        data_for_save.pay_quantity,
                        entity=data_for_save.entity,
                    )
                    return instance, delta
                elif instance.delivery_form_payment == 3 and isinstance(
                    client, LogicCardEggs
                ):
                    cur_balance.tails.current_tail_form_two += abs(delta)
                    cur_balance.tails.active_tails_form_two += 1
                    data_for_save_asdict["pay_quantity"] = abs(delta)
                    cur_balance.tails.data_number_json_cash.update(
                        {general_uuid: data_for_save_asdict}
                    )
                    cur_balance.tails.save()
                    delta_compare_and_send_message(
                        delta,
                        client,
                        instance,
                        text_client_dict[client.__class__.__name__][1],
                        data_for_save.pay_quantity,
                        entity=data_for_save.entity,
                    )
                    return instance, delta
                else:
                    cur_balance.tails.current_tail_form_one += abs(delta)
                    cur_balance.tails.active_tails_form_one += 1
                    data_for_save_asdict["pay_quantity"] = abs(delta)
                    cur_balance.tails.data_number_json.update(
                        {general_uuid: data_for_save_asdict}
                    )
                    cur_balance.tails.save()
                    delta_compare_and_send_message(
                        delta,
                        client,
                        instance,
                        text_client_dict[client.__class__.__name__][1],
                        data_for_save.pay_quantity,
                        entity=data_for_save.entity,
                    )
                    return instance, delta
            else:
                raise custom_error(
                    construct_error_text(
                        instance.pk,
                        text_client_dict[client.__class__.__name__][2],
                        inital_payments_amount,
                        data_for_save.pay_quantity,
                        instance.__dict__[pay_dict[client.__class__.__name__]],
                        round(delta, 2),
                        data_for_save.entity,
                    ),
                    434,
                )
        else:
            delta_compare_and_send_message(
                delta,
                client,
                instance,
                text_client_dict[client.__class__.__name__][1],
                data_for_save.pay_quantity,
                entity=data_for_save.entity,
            )
            instance.__dict__[
                pay_dict[client.__class__.__name__]
            ] += data_for_save.pay_quantity
            return instance, 0


def compare_UPD_and_payments(
    instance: BaseDealEggsModel,
    client: BuyerCardEggs | SellerCardEggs | LogicCardEggs,
    data_for_save: PayOrderDataForSave,
    general_uuid: str = str(uuid.uuid4()),
) -> BaseDealEggsModel:
    """
    Сравнивает сумму в УПД и сумму платежных поручений.
    """
    pay_dict = {
        "SellerCardEggs": "deal_our_pay_amount",
        "BuyerCardEggs": "deal_buyer_pay_amount",
        "LogicCardEggs": "logic_our_pay_amount",
    }
    UPD_dict = {
        "SellerCardEggs": "deal_our_debt_UPD",
        "BuyerCardEggs": "deal_buyer_debt_UPD",
        "LogicCardEggs": "logic_our_debt_UPD",
    }
    dates_dict = {
        "SellerCardEggs": "actual_loading_date",
        "BuyerCardEggs": "actual_unloading_date",
    }

    def delta_compare(
        instance: BaseDealEggsModel,
        client: BuyerCardEggs | SellerCardEggs | LogicCardEggs,
        data_for_save: PayOrderDataForSave,
    ) -> BaseDealEggsModel:
        delta = (
            instance.__dict__[pay_dict[client.__class__.__name__]]
            - data_for_save.pay_quantity
        )
        instance.__dict__[UPD_dict[client.__class__.__name__]] = (
            data_for_save.pay_quantity
        )

        # add actual dates from UPD
        if isinstance(client, BuyerCardEggs) or isinstance(client, SellerCardEggs):
            try:
                try:
                    date_save = datetime.strptime(data_for_save.date, "%d/%m/%Y").date()
                except ValueError:
                    try:
                        date_save = datetime.strptime(
                            data_for_save.date, "%d.%m.%Y"
                        ).date()
                    except ValueError:
                        raise custom_error(
                            "eroor convert date in DealPayOrderUPDservice", 433
                        )
                instance.__dict__[dates_dict[client.__class__.__name__]] = (
                    date_save.strftime("%Y-%m-%d")
                )
            except (TypeError, KeyError) as e:
                raise custom_error(f"wrong date format in request {e}", 433)
        if delta < 0:
            # недоплата, сумма по УПД больше, чем внесено. (может стать отрицательным)
            instance.__dict__[pay_dict[client.__class__.__name__]] = delta
            text_val = 0
            delta_UPD_send_message(
                delta, text_val, client, instance, entity=data_for_save.entity
            )
            return instance
        elif delta > 0:
            # Переплата по УПД, разница в депозит.
            if not cur_balance.tails:
                cur_balance.tails = create_tail_model_to_balance()
                cur_balance.save()
            instance.__dict__[pay_dict[client.__class__.__name__]] = 0
            if instance.cash and isinstance(client, BuyerCardEggs):
                cur_balance.tails.current_tail_form_two += delta
                cur_balance.tails.active_tails_form_two += 1
                cur_balance.tails.data_number_json_cash.update(
                    {general_uuid: asdict(data_for_save)}
                )
                cur_balance.tails.save()
                text_val = 2
                delta_UPD_send_message(
                    delta, text_val, client, instance, entity=data_for_save.entity
                )
                return instance
            elif instance.delivery_form_payment == 3 and isinstance(
                client, LogicCardEggs
            ):
                cur_balance.tails.current_tail_form_two += delta
                cur_balance.tails.active_tails_form_two += 1
                cur_balance.tails.data_number_json_cash.update(
                    {general_uuid: asdict(data_for_save)}
                )
                cur_balance.tails.save()
                text_val = 2
                delta_UPD_send_message(
                    delta, text_val, client, instance, entity=data_for_save.entity
                )
                return instance
            elif instance.cash and isinstance(client, SellerCardEggs):
                cur_balance.tails.current_tail_form_one += delta
                cur_balance.tails.active_tails_form_one += 1
                cur_balance.tails.data_number_json.update(
                    {general_uuid: asdict(data_for_save)}
                )
                cur_balance.tails.save()
                text_val = 2
                delta_UPD_send_message(
                    delta, text_val, client, instance, entity=data_for_save.entity
                )
                return instance
            elif not instance.cash:
                cur_balance.tails.current_tail_form_one += delta
                cur_balance.tails.active_tails_form_one += 1
                cur_balance.tails.data_number_json.update(
                    {general_uuid: asdict(data_for_save)}
                )
                cur_balance.tails.save()
                text_val = 2
                delta_UPD_send_message(
                    delta, text_val, client, instance, entity=data_for_save.entity
                )
                return instance
            else:
                raise custom_error("error in compare", 433)
        else:
            # Внесенная сумма равна УПД.
            instance.__dict__[pay_dict[client.__class__.__name__]] = 0
            text_val = 1
            delta_UPD_send_message(
                delta, text_val, client, instance, entity=data_for_save.entity
            )
            return instance

    if instance.entity:
        cur_balance = get_cur_balance(instance.entity, client)
    else:
        raise custom_error(
            f"base deal: {instance.pk} field entity -> None! pay error", 433
        )

    if instance.__dict__[UPD_dict[client.__class__.__name__]]:
        if not data_for_save.from_oneC:
            raise custom_error(
                f"У сделки №{instance.pk}, УПД уже загружен. "
                + "Проверьте введенные данные! \n Если это корректирующий УПД нажмите - Подтвердить",
                436,
            )
        else:
            instance = sub_upd_amount_if_correct(instance, client, data_for_save)
            data_for_save.correct = True
            return delta_compare(instance, client, data_for_save)
    else:
        return delta_compare(instance, client, data_for_save)


def sub_upd_amount_if_correct(
    instance: BaseDealEggsModel,
    client: BuyerCardEggs | SellerCardEggs | LogicCardEggs,
    data_for_save: PayOrderDataForSave,
) -> BaseDealEggsModel:
    """
    Вычетает значение предыдущей упд при корректировке
    """
    json_key = data_for_save.doc_type + str(datetime.now())[:-7]
    if isinstance(client, BuyerCardEggs):
        if instance.deal_buyer_debt_UPD == 0:
            raise custom_error(
                "wrong json data in pay json in correct UPD, correct, but buyer has no UPD",
                433,
            )
        else:
            instance.deal_buyer_pay_amount += instance.deal_buyer_debt_UPD
            instance.deal_buyer_debt_UPD = 0
            instance.documents.deal_docs_links_json[json_key] = str(
                instance.documents.UPD_outgoing
            )  # TODO !!
    elif isinstance(client, SellerCardEggs):
        if instance.deal_our_debt_UPD == 0:
            raise custom_error(
                "wrong json data in pay json in correct UPD, correct, but seller has no UPD",
                433,
            )
        else:
            instance.deal_our_pay_amount += instance.deal_our_debt_UPD
            instance.deal_our_debt_UPD = 0
            instance.documents.deal_docs_links_json[json_key] = str(
                instance.documents.UPD_incoming
            )
    elif isinstance(client, LogicCardEggs):
        if data_for_save.doc_type == "application_contract_logic":
            if instance.logic_our_debt_for_app_contract == 0:
                raise custom_error(
                    "wrong json data in pay json in correct UPD, correct, but logic has no app cont",
                    433,
                )
            else:
                instance.logic_our_pay_amount += (
                    instance.logic_our_debt_for_app_contract
                )
                instance.logic_our_debt_for_app_contract = 0
                instance.documents.deal_docs_links_json[json_key] = str(
                    instance.documents.application_contract_logic
                )
        elif data_for_save.doc_type in [
            "UPD_logic",
            "account_invoicing_logic",
            "logic_act",
        ]:
            if instance.logic_our_debt_UPD == 0:
                raise custom_error(
                    "wrong json data in pay json in correct UPD, correct, but logic has no UPD",
                    433,
                )
            else:
                instance.logic_our_pay_amount += instance.logic_our_debt_UPD
                instance.logic_our_debt_UPD = 0
                instance.documents.deal_docs_links_json[json_key] = str(
                    instance.documents.UPD_logic
                )
        else:
            raise custom_error("wrong json data in pay json in correct UPD", 433)
        instance.delivery_cost = 0
    else:
        raise custom_error("wrong json data in pay json in correct UPD", 433)
    instance.documents.save()
    return instance


def role_check_and_sub_if_1c(
    user_role: str,
    instance: BaseDealEggsModel,
    client: BuyerCardEggs | SellerCardEggs | LogicCardEggs,
    data_for_save: PayOrderDataForSave,
) -> BaseDealEggsModel:
    if user_role == "12":
        instance = sub_upd_amount_if_correct(instance, client, data_for_save)
    return instance
