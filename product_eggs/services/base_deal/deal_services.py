from collections import OrderedDict
from datetime import datetime

from rest_framework import status
from rest_framework.response import Response

from django.core.exceptions import ObjectDoesNotExist
from django.db.models import F, Q

from product_eggs.services.messages.messages_library import MessageLibrarrySend
from product_eggs.models.base_client import BuyerCardEggs, LogicCardEggs, SellerCardEggs
from product_eggs.models.base_deal import BaseDealEggsModel
from product_eggs.models.additional_expense import AdditionalExpenseEggs
from product_eggs.models.documents import DocumentsDealEggsModel
from product_eggs.services.create_model import CreatorNewModel
from product_eggs.serializers.additional_expense_serializers import (
    AdditionalExpenseSerializer,
)
from product_eggs.services.validationerror import custom_error
from users.models import CustomUser


def check_status_then_change():
    """
    Check fields base_model, then change next status.
    Raise if ...
    """


def docs_for_application_seller_create() -> DocumentsDealEggsModel:
    """create deal_documents_model for app seller (аванс) if none"""

    origins_model = CreatorNewModel(("OriginsDealEggs",))
    origins_model.create()
    deal_documents_model = CreatorNewModel(
        ("DocumentsDealEggsModel",),
        origins=origins_model.new_models[0],
    )
    deal_documents_model.create()
    return deal_documents_model.new_models[0]


def check_relation_return_new_deal_docs(
    instance: BaseDealEggsModel,
) -> DocumentsDealEggsModel:
    """
    Создает внешний ключ на модель документов по сделке.
    if sucess set deal status -> 1.
    """
    if instance.documents is None:
        origins_model = CreatorNewModel(("OriginsDealEggs",))
        origins_model.create()
        deal_documents_model = CreatorNewModel(
            ("DocumentsDealEggsModel",),
            edo_seller_documents=instance.seller.documents_contract.docs_for_edo,
            edo_buyer_documents=instance.buyer.documents_contract.docs_for_edo,
            # edo_logic_documents=instance.current_logic.documents_contract.docs_for_edo,
            origins=origins_model.new_models[0],
        )
        deal_documents_model.create()
        return deal_documents_model.new_models[0]
    else:
        raise custom_error(f"base model: {instance}, docs field has relation!", 433)


def delivery_by_client_check_and_return_logic(
    client: SellerCardEggs | BuyerCardEggs,
) -> LogicCardEggs:
    try:
        return LogicCardEggs.objects.get(inn=client.inn)
    except (ObjectDoesNotExist, KeyError):
        raise custom_error(
            f"Доставка от {client} - ошибка: Указанный в просчете {client} не числится в базе перевозчиков. \
            Создайте перевозчика для данного {client}."
        )


def check_pre_status_for_create(instance: BaseDealEggsModel, status: int) -> None:
    """
    Check previous status base model.
    """
    if instance.status != status:
        raise custom_error(
            f"in model: {instance}, status: {status}, cant update model.", 433
        )


def get_additional_exp_detail(instance: BaseDealEggsModel) -> OrderedDict:
    """
    Возвращает детали дополнительного расхода по сделке.
    """
    model = AdditionalExpenseEggs.objects.get(id=instance.additional_expense)
    return_data = AdditionalExpenseSerializer(model)
    return return_data.data


def status_check(instance: BaseDealEggsModel, status: list[int]) -> None:
    """
    Check status calc, conf_calc, deal, complete_deal.
    """
    if instance.status not in status:
        raise custom_error(
            "Check status base_model, entry data, instance: "
            f"{instance}, status: {instance.status}",
            433,
        )


def base_deal_logs_saver(
    instance: BaseDealEggsModel, serializer_data: OrderedDict
) -> None:
    """
    Save data in create or change moment, model BaseDealEggsModel.
    """
    match instance.status:
        case 1:
            instance.log_status_calc_query.update({**serializer_data})
            instance.save()
        case 2:
            instance.log_status_conf_calc_query.update({**serializer_data})
            instance.save()
        case 3:
            instance.log_status_deal_query.update({**serializer_data})
            instance.save()
        case _:
            pass


def base_deal_edit_saver(
    instance: BaseDealEggsModel, serializer_data: OrderedDict, user: CustomUser
) -> BaseDealEggsModel:
    """
    Save data in create or change moment, model BaseDealEggsModel.
    """
    date = str(datetime.today())
    instance.log_status_edit_query.update(
        {date: {"edited_by": user.username, "data": {**serializer_data}}}
    )
    return instance


def get_sum_seller(instance: BaseDealEggsModel) -> float:
    """
    calc sum seller product for current deal model
    """
    sum_seller = (
        int(instance.cB_white) / 10 * instance.seller_cB_white_cost
        + int(instance.cB_cream) / 10 * instance.seller_cB_cream_cost
        + int(instance.cB_brown) / 10 * instance.seller_cB_brown_cost
        + int(instance.c0_white) / 10 * instance.seller_c0_white_cost
        + int(instance.c0_cream) / 10 * instance.seller_c0_cream_cost
        + int(instance.c0_brown) / 10 * instance.seller_c0_brown_cost
        + int(instance.c1_white) / 10 * instance.seller_c1_white_cost
        + int(instance.c1_cream) / 10 * instance.seller_c1_cream_cost
        + int(instance.c1_brown) / 10 * instance.seller_c1_brown_cost
        + int(instance.c2_white) / 10 * instance.seller_c2_white_cost
        + int(instance.c2_cream) / 10 * instance.seller_c2_cream_cost
        + int(instance.c2_brown) / 10 * instance.seller_c2_brown_cost
        + int(instance.c3_white) / 10 * instance.seller_c3_white_cost
        + int(instance.c3_cream) / 10 * instance.seller_c3_cream_cost
        + int(instance.c3_brown) / 10 * instance.seller_c3_brown_cost
        + int(instance.dirt) / 10 * instance.seller_dirt_cost
        + int(instance.dirt_nasechka) / 10 * instance.seller_dirt_nasechka_cost
    )
    return sum_seller


def get_sum_buyer(instance: BaseDealEggsModel) -> float:
    """
    calc sum buyer product for current deal model
    """
    sum_buyer = (
        int(instance.cB_white) / 10 * instance.buyer_cB_white_cost
        + int(instance.cB_cream) / 10 * instance.buyer_cB_cream_cost
        + int(instance.cB_brown) / 10 * instance.buyer_cB_brown_cost
        + int(instance.c0_white) / 10 * instance.buyer_c0_white_cost
        + int(instance.c0_cream) / 10 * instance.buyer_c0_cream_cost
        + int(instance.c0_brown) / 10 * instance.buyer_c0_brown_cost
        + int(instance.c1_white) / 10 * instance.buyer_c1_white_cost
        + int(instance.c1_cream) / 10 * instance.buyer_c1_cream_cost
        + int(instance.c1_brown) / 10 * instance.buyer_c1_brown_cost
        + int(instance.c2_white) / 10 * instance.buyer_c2_white_cost
        + int(instance.c2_cream) / 10 * instance.buyer_c2_cream_cost
        + int(instance.c2_brown) / 10 * instance.buyer_c2_brown_cost
        + int(instance.c3_white) / 10 * instance.buyer_c3_white_cost
        + int(instance.c3_cream) / 10 * instance.buyer_c3_cream_cost
        + int(instance.c3_brown) / 10 * instance.buyer_c3_brown_cost
        + int(instance.dirt) / 10 * instance.buyer_dirt_cost
        + int(instance.dirt_nasechka) / 10 * instance.buyer_dirt_nasechka_cost
    )
    return sum_buyer


def search_payments(client_type: str, payment_date: datetime | str):
    """
    search not close finance deals, filter for client
    """
    if isinstance(payment_date, str):
        date_save = datetime.strptime(payment_date, "%Y-%m-%d")
    else:
        date_save = payment_date

    match client_type:
        case "seller":
            seller_deals = (
                BaseDealEggsModel.objects.exclude(documents=None)
                .exclude(Q(documents__UPD_incoming=""))
                .exclude(deal_our_pay_amount=0)
                .filter(payback_day_for_us__lte=date_save)
                .select_related("documents", "seller", "buyer", "current_logic")
                .annotate(
                    seller_name_orm=F("seller__requisites__name"),
                    buyer_name_orm=F("buyer__requisites__name"),
                    logic_name_orm=F("current_logic__requisites__name"),
                )
                .order_by("payback_day_for_us")
            )
            return seller_deals if len(seller_deals) > 0 else None
        case "buyer":
            buyer_deals = (
                BaseDealEggsModel.objects.exclude(documents=None)
                .exclude(Q(documents__UPD_outgoing=""))
                .exclude(deal_buyer_pay_amount=0)
                .filter(payback_day_for_buyer__lte=date_save)
                .select_related("documents", "seller", "buyer", "current_logic")
                .annotate(
                    seller_name_orm=F("seller__requisites__name"),
                    buyer_name_orm=F("buyer__requisites__name"),
                    logic_name_orm=F("current_logic__requisites__name"),
                )
                .order_by("payback_day_for_buyer")
            )
            return buyer_deals if len(buyer_deals) > 0 else None
        case "logic":
            logic_deals = (
                BaseDealEggsModel.objects.exclude(documents=None)
                .exclude(Q(documents__application_contract_logic=""))
                .exclude(logic_our_pay_amount=0)
                .filter(payback_day_for_us_logic__lte=date_save)
                .select_related("documents", "seller", "buyer", "current_logic")
                .annotate(
                    seller_name_orm=F("seller__requisites__name"),
                    buyer_name_orm=F("buyer__requisites__name"),
                    logic_name_orm=F("current_logic__requisites__name"),
                )
                .order_by("payback_day_for_us_logic")
            )
            return logic_deals if len(logic_deals) > 0 else None
        case _:
            return None


def finance_discipline_search(client_type: str, client_inn: str):
    """ """
    match client_type:
        case "seller":
            seller_deals = (
                BaseDealEggsModel.objects.exclude(documents=None)
                .filter(seller=client_inn)
                .exclude(Q(documents__UPD_incoming=""))
                .filter(deal_our_pay_amount=0)
                .select_related(
                    "documents",
                    "seller",
                )
                .annotate(
                    seller_name_orm=F("seller__requisites__name"),
                )
            )
            return seller_deals

        case "buyer":
            buyer_deals = (
                BaseDealEggsModel.objects.exclude(documents=None)
                .filter(buyer=client_inn)
                .exclude(Q(documents__UPD_outgoing=""))
                .filter(deal_buyer_pay_amount=0)
                .select_related("documents", "buyer")
                .annotate(
                    buyer_name_orm=F("buyer__requisites__name"),
                )
            )
            return buyer_deals

        case "logic":
            logic_deals = (
                BaseDealEggsModel.objects.exclude(documents=None)
                .filter(current_logic=client_inn)
                .exclude(Q(documents__UPD_logic=""))
                .filter(logic_our_pay_amount=0)
                .select_related("documents", "current_logic")
                .annotate(
                    logic_name_orm=F("current_logic__requisites__name"),
                )
            )
            return logic_deals
        case _:
            return None


def calc_expense_total_for_margin(
    cur_expense: AdditionalExpenseEggs,
    cash: bool = False,
) -> float:
    """
    добавляет к сумме по форме 2 -> 20 % для рассчета маржи
    """
    result_form2 = 0
    if cash:
        return cur_expense.expense_total
    else:
        if cur_expense.expense_total_form_2:
            result_form2 = 0.2 * cur_expense.expense_total_form_2
        return cur_expense.expense_total + result_form2


# @transaction.atomic
def delivery_edit_service(
    instance: BaseDealEggsModel,
    cur_deal_val_data: OrderedDict,
) -> BaseDealEggsModel:
    try:
        change_to_delivery_seller = cur_deal_val_data["delivery_by_seller"]
    except KeyError:
        change_to_delivery_seller = None
    try:
        change_to_delivery_buyer = cur_deal_val_data["delivery_by_buyer"]
    except KeyError:
        change_to_delivery_buyer = None

    if change_to_delivery_seller or change_to_delivery_buyer:
        if change_to_delivery_seller:
            client = instance.seller
        else:
            client = instance.buyer
        if instance.additional_expense:
            instance.additional_expense.logic_pay = 0
            instance.additional_expense.save()
        cur_logic = delivery_by_client_check_and_return_logic(client)
        instance.current_logic = cur_logic
        instance.logic_confirmed = True  # TODO >> mb mv
        instance.delivery_cost = 0

    return instance


def delivery_by_client(
    instance: BaseDealEggsModel,
    serializer,
    loger: bool = False,
) -> Response | None:
    if isinstance(serializer.validated_data, OrderedDict):
        if loger:
            if instance.delivery_by_seller or instance.delivery_by_buyer:
                if instance.delivery_by_seller:
                    client = instance.seller
                    message_action = "logic_confirmed_delivery_by_seller"
                else:
                    client = instance.buyer
                    message_action = "logic_confirmed_delivery_by_buyer"

                cur_logic = delivery_by_client_check_and_return_logic(client)
                serializer.validated_data["current_logic"] = cur_logic
                serializer.validated_data["logic_confirmed"] = True

                message1 = MessageLibrarrySend("calc_confirmed", instance)
                message1.send_message()
                message = MessageLibrarrySend(message_action, instance)
                message.send_message()
                serializer.is_valid(raise_exception=True)
                serializer.save()
                base_deal_logs_saver(instance, serializer.data)
                return Response(status=status.HTTP_200_OK)
        else:
            try:
                if serializer.validated_data["delivery_by_seller"]:
                    client = instance.seller
                    cur_logic = delivery_by_client_check_and_return_logic(client)
                    serializer.is_valid(raise_exception=True)
                    serializer.save()
                    return Response(status=status.HTTP_200_OK)
            except KeyError:
                pass
            try:
                if serializer.validated_data["delivery_by_buyer"]:
                    client = instance.buyer
                    cur_logic = delivery_by_client_check_and_return_logic(client)
                    serializer.is_valid(raise_exception=True)
                    serializer.save()
                    return Response(status=status.HTTP_200_OK)
            except KeyError:
                pass
        return None


def check_for_delivery_logic(
    instance: BaseDealEggsModel, serilizer_val_data: OrderedDict
) -> None:
    """
    check basedeal model for current_logic and app_contract, if not delivery by client
    """
    try:  # TODO fix kostil!!!!!
        if serilizer_val_data["current_logic"]:
            return
    except (KeyError, AttributeError):
        pass
    try:
        if serilizer_val_data["delivery_by_buyer"]:
            return
    except (KeyError, AttributeError):
        pass
    try:
        if serilizer_val_data["delivery_by_seller"]:
            return
    except (KeyError, AttributeError):
        pass
    if instance.delivery_by_buyer or instance.delivery_by_seller:
        return
    else:
        if not instance.current_logic and not instance.logic_our_debt_for_app_contract:
            raise custom_error(
                f"Для продолжения работы с {instance}, добавьте перевозчика и договор-заявку."
            )
        elif not instance.current_logic:
            raise custom_error(
                f"Для продолжения работы с {instance}, добавьте перевозчика."
            )
        elif not instance.logic_our_debt_for_app_contract:
            raise custom_error(
                f"Для продолжения работы с {instance}, добавьте договор-заявку."
            )
        else:
            pass


def corect_deal_fields(instance: BaseDealEggsModel, correct_fields: dict):
    if len(correct_fields) and instance:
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
        for field_key, field_data in correct_fields.items():
            if field_key in deal_exepted_fields:
                instance.__dict__[field_key] = field_data
            else:
                raise custom_error(
                    f"correct deal №{instance.pk} fields (UPD) error, field not in deal_update_fields keys",
                    433,
                )
        instance.save()


def calc_sebes(instance: BaseDealEggsModel):
    """calc sebes for stock deal"""
    all_expense = (
        instance.additional_expense.logic_pay
        + instance.additional_expense.bonus
        + instance.additional_expense.expense_total
        + instance.delivery_cost
    )
    eggs_amount = (
        instance.cB_white
        + instance.cB_cream
        + instance.cB_brown
        + instance.c0_white
        + instance.c0_cream
        + instance.c0_brown
        + instance.c1_white
        + instance.c1_cream
        + instance.c1_brown
        + instance.c2_white
        + instance.c2_cream
        + instance.c2_brown
        + instance.c3_white
        + instance.c3_cream
        + instance.c3_brown
        + instance.dirt
        + instance.dirt_nasechka
    ) / 10
    return all_expense / eggs_amount
