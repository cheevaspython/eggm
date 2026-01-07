from dataclasses import asdict
from datetime import datetime
from typing import OrderedDict

from django.db import transaction

from general_layout.deal.models.additional_expense import AdditionalExpense
from product_eggs.models.additional_expense import AdditionalExpenseEggs
from product_eggs.models.base_deal import BaseDealEggsModel
from product_eggs.serializers.additional_simple import (
    AdditionalExpenseOnlyJsonSerializer,
)
from product_eggs.services.data_class import AdditionalExpenseData
from product_eggs.services.data_class.data_class_statistic import (
    AdditionalStats,
    AdditionalStatsDeals,
)
from product_eggs.services.decorators import try_decorator_param
from product_eggs.services.validationerror import custom_error


@try_decorator_param(("KeyError",))
def parse_additional_tmp_json(val_data: OrderedDict) -> AdditionalExpenseData | None:
    """
    Парсит данные на наличие tmp_json.
    """
    if val_data["tmp_json"]:
        data_for_save = AdditionalExpenseData(**val_data["tmp_json"])
        return data_for_save


@try_decorator_param(("KeyError",))
def parse_additional_tmp_multi_json(
    instance: AdditionalExpenseEggs, val_data: OrderedDict
) -> AdditionalExpenseEggs | None:
    """
    Парсит данные на наличие tmp_multi_json.
    """
    if val_data["tmp_multi_json"]:
        for cur_tmp in list(val_data["tmp_multi_json"].values()):
            data_for_save = AdditionalExpenseData(**cur_tmp)
            if data_for_save.logic:
                instance = put_additional_logic(instance, data_for_save)
            elif data_for_save.bonus:
                instance.expense_detail_json.update(
                    {str(datetime.today()): asdict(data_for_save)}
                )
                instance.bonus = float(data_for_save.expense)
            elif data_for_save.cash:
                instance.expense_detail_json.update(
                    {str(datetime.today()): asdict(data_for_save)}
                )
                instance.expense_total_form_2 += float(data_for_save.expense)
            elif not data_for_save.cash:
                instance.expense_detail_json.update(
                    {str(datetime.today()): asdict(data_for_save)}
                )
                instance.expense_total_form_1 += float(data_for_save.expense)
            else:
                raise custom_error("error in update_expense, type tmp json error", 433)
        instance.tmp_multi_json = {}
        instance.save()
        return instance
    return None


def sub_json_data_from_additionalexp(
    instance: AdditionalExpenseEggs, key_json: str
) -> AdditionalExpenseEggs:

    cur_exp_json = instance.expense_detail_json[key_json]

    if cur_exp_json.get("cash"):
        instance.expense_total_form_2 -= cur_exp_json["expense"]
    elif cur_exp_json.get("logic"):
        instance.logic_pay = 0
        instance.logic_name = None
    elif cur_exp_json.get("bonus"):
        instance.bonus = 0
    elif not cur_exp_json.get("cash"):
        instance.expense_total_form_1 -= cur_exp_json["expense"]
    else:
        raise custom_error("error in edit_expense", 433)

    return instance


def add_json_pay_to_additionalexp(
    instance: AdditionalExpenseEggs, key_json: str
) -> AdditionalExpenseEggs:
    cur_exp_json = instance.expense_detail_json[key_json]
    cur_exp_json["pay_date"] = str(datetime.now().date())
    return instance


@transaction.atomic
def put_additional_logic(
    instance: AdditionalExpenseEggs, data_for_save: AdditionalExpenseData
) -> AdditionalExpenseEggs:
    instance.expense_detail_json = {
        key: val
        for key, val in instance.expense_detail_json.items()
        if not val.get("logic", None)
    }
    instance.expense_detail_json.update({str(datetime.today()): asdict(data_for_save)})
    instance.logic_pay = float(data_for_save.expense)
    return instance


@try_decorator_param((KeyError,))
def get_clients_statistic() -> tuple[list[AdditionalExpense], list[AdditionalExpense]]:
    seller_exp_qry: list[AdditionalExpense] = []
    buyer_exp_qry: list[AdditionalExpense] = []
    seller_exp_book = dict[str, set]
    queryset = AdditionalExpense.objects.all()
    for query in queryset:
        if query.expense_detail_json["seller"]:
            seller_exp_book[query.base_deal_model.seller.requisites.name]
            seller_exp_qry.append(query)
        elif query.expense_detail_json["buyer"]:
            buyer_exp_qry.append(query)
    return (seller_exp_qry, buyer_exp_qry)


def get_statistic_additional() -> dict:
    deals = BaseDealEggsModel.objects.select_related(
        "seller",
        "buyer",
        "seller__requisites",
        "buyer__requisites",
        "additional_expense",
    ).filter(is_active=True)

    result: dict[str, list] = {
        "piligrim": list(),
        "mercury": list(),
    }
    entitys = [
        ["piligrim", "5612163931"],
        ["mercury", "5048057438"],
    ]

    for entity in entitys:
        tmp_inns__seller: dict[str, AdditionalStats] = {}
        tmp_inns__buyer: dict[str, AdditionalStats] = {}
        for deal in deals.filter(entity=entity[1]):
            for _, v in deal.additional_expense.expense_detail_json.items():
                if v["seller"]:
                    concat_key = deal.seller.pk + "___seller"
                    try:
                        pay_date = v["pay_date"]
                    except KeyError:
                        pay_date = False
                    if concat_key in tmp_inns__seller.keys():
                        # 1: create AdditionalStatsDeals, compare!
                        # 2: if his in deals -> pass
                        tmp_inns__seller[concat_key].expenses += v["expense"]
                        tmp_inns__seller[concat_key].payed_expenses += (
                            v["expense"] if pay_date else 0
                        )
                        tmp_inns__seller[concat_key].deals.append(
                            asdict(
                                AdditionalStatsDeals(
                                    deal.pk, deal.actual_unloading_date, v
                                )
                            )
                        )
                    else:
                        deal_data = AdditionalStats(
                            inn=deal.seller.pk,
                            name=deal.seller.requisites.name,
                            client_type="seller",
                            expenses=v["expense"],
                            payed_expenses=v["expense"] if pay_date else 0,
                            deals=[
                                asdict(
                                    AdditionalStatsDeals(
                                        deal.pk, deal.actual_unloading_date, v
                                    )
                                )
                            ],
                        )
                        tmp_inns__seller[concat_key] = deal_data

                if v["buyer"]:
                    concat_key = deal.buyer.pk + "___buyer"
                    try:
                        # convert_date_UPD = datetime.strptime(dat, '%d/%m/%Y').date()
                        pay_date = v["pay_date"]
                    except KeyError:
                        pay_date = False
                    if concat_key in tmp_inns__buyer.keys():
                        # 1: create AdditionalStatsDeals, compare!
                        # 2: if his in deals -> pass
                        tmp_inns__buyer[concat_key].expenses += v["expense"]
                        tmp_inns__buyer[concat_key].payed_expenses += (
                            v["expense"] if pay_date else 0
                        )
                        tmp_inns__buyer[concat_key].deals.append(
                            asdict(
                                AdditionalStatsDeals(
                                    deal.pk, deal.actual_unloading_date, v
                                )
                            )
                        )
                    else:
                        deal_data = AdditionalStats(
                            inn=deal.buyer.pk,
                            name=deal.buyer.requisites.name,
                            client_type="buyer",
                            expenses=v["expense"],
                            payed_expenses=v["expense"] if pay_date else 0,
                            deals=[
                                asdict(
                                    AdditionalStatsDeals(
                                        deal.pk, deal.actual_unloading_date, v
                                    )
                                )
                            ],
                        )
                        tmp_inns__buyer[concat_key] = deal_data
        result[entity[0]].append(
            asdict(data_class)
            for data_class in list(tmp_inns__seller.values())
            + list(tmp_inns__buyer.values())
        )
    return result
