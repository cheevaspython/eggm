from django.core.exceptions import ObjectDoesNotExist
from django.db.models import (
    Q,
    F,
    IntegerField,
    Value,
    When,
    Case,
    FloatField,
)
from django.db.models.functions import Now
from django.db.models.expressions import RawSQL

from product_eggs.models.base_deal import BaseDealEggsModel
from product_eggs.serializers.base_deal_serializers import (
    BaseCompDealEggsNameSerializer,
    BaseDealEggsNameSerializer,
    CalculateEggsNamesSerializer,
    ConfirmedCalculateEggsNameSerializer,
)
from product_eggs.services.validationerror import custom_error

base_deal_serializers = {
    "calculate": CalculateEggsNamesSerializer,
    "conf_calculate": ConfirmedCalculateEggsNameSerializer,
    "base_deal": BaseDealEggsNameSerializer,
    "comp_base_deal": BaseCompDealEggsNameSerializer,
}


def get_base_deal_orm_request(
    base_deal_status: int,
) -> (
    CalculateEggsNamesSerializer
    | ConfirmedCalculateEggsNameSerializer
    | BaseDealEggsNameSerializer
    | BaseCompDealEggsNameSerializer
):
    """
    ОРМ запросы с подсчетом сумм
    """
    match base_deal_status:
        case 1:
            calc_orm_request = CalculateEggsNamesSerializer(
                BaseDealEggsModel.objects.filter(is_active=True, status=1)
                .select_related(
                    "seller",
                    "buyer",
                    "owner",
                    "seller__requisites",
                    "buyer__requisites",
                    "comment_json",
                    "seller__manager",
                    "buyer__manager",
                    "additional_expense",
                    "documents",
                    "documents__origins",
                    "application_from_buyer",
                    "application_from_seller",
                    "application_from_buyer__owner",
                    "application_from_seller__owner",
                )
                .annotate(
                    sum_seller_orm=F("cB_white") / 10 * F("seller_cB_white_cost")
                    + F("cB_cream") / 10 * F("seller_cB_cream_cost")
                    + F("cB_brown") / 10 * F("seller_cB_brown_cost")
                    + F("c0_white") / 10 * F("seller_c0_white_cost")
                    + F("c0_cream") / 10 * F("seller_c0_cream_cost")
                    + F("c0_brown") / 10 * F("seller_c0_brown_cost")
                    + F("c1_white") / 10 * F("seller_c1_white_cost")
                    + F("c1_cream") / 10 * F("seller_c1_cream_cost")
                    + F("c1_brown") / 10 * F("seller_c1_brown_cost")
                    + F("c2_white") / 10 * F("seller_c2_white_cost")
                    + F("c2_cream") / 10 * F("seller_c2_cream_cost")
                    + F("c2_brown") / 10 * F("seller_c2_brown_cost")
                    + F("c3_white") / 10 * F("seller_c3_white_cost")
                    + F("c3_cream") / 10 * F("seller_c3_cream_cost")
                    + F("c3_brown") / 10 * F("seller_c3_brown_cost")
                    + F("dirt") / 10 * F("seller_dirt_cost")
                    + F("dirt_nasechka") / 10 * F("seller_dirt_nasechka_cost"),
                    sum_buyer_orm=F("cB_white") / 10 * F("buyer_cB_white_cost")
                    + F("cB_cream") / 10 * F("buyer_cB_cream_cost")
                    + F("cB_brown") / 10 * F("buyer_cB_brown_cost")
                    + F("c0_white") / 10 * F("buyer_c0_white_cost")
                    + F("c0_cream") / 10 * F("buyer_c0_cream_cost")
                    + F("c0_brown") / 10 * F("buyer_c0_brown_cost")
                    + F("c1_white") / 10 * F("buyer_c1_white_cost")
                    + F("c1_cream") / 10 * F("buyer_c1_cream_cost")
                    + F("c1_brown") / 10 * F("buyer_c1_brown_cost")
                    + F("c2_white") / 10 * F("buyer_c2_white_cost")
                    + F("c2_cream") / 10 * F("buyer_c2_cream_cost")
                    + F("c2_brown") / 10 * F("buyer_c2_brown_cost")
                    + F("c3_white") / 10 * F("buyer_c3_white_cost")
                    + F("c3_cream") / 10 * F("buyer_c3_cream_cost")
                    + F("c3_brown") / 10 * F("buyer_c3_brown_cost")
                    + F("dirt") / 10 * F("buyer_dirt_cost")
                    + F("dirt_nasechka") / 10 * F("buyer_dirt_nasechka_cost"),
                    seller_manager_orm=F("seller__manager__username"),
                    buyer_manager_orm=F("buyer__manager__username"),
                    application_from_seller_orm=F(
                        "application_from_seller__owner__username"
                    ),
                    application_from_buyer_orm=F(
                        "application_from_buyer__owner__username"
                    ),
                    owner_name_orm=F("owner__username"),
                    seller_name_orm=F("seller__requisites__name"),
                    buyer_name_orm=F("buyer__requisites__name"),
                    expense_total_orm=F("additional_expense__expense_total"),
                    expense_bonus_orm=F("additional_expense__bonus"),
                    expense_logic_pay_orm=F("additional_expense__logic_pay"),
                    expense_logic_name_orm=F("additional_expense__logic_name"),
                    expense_detail_json_orm=F(
                        "additional_expense__expense_detail_json"
                    ),
                ),
                many=True,
            )
            return calc_orm_request

        case 2:
            conf_calc_orm_request = ConfirmedCalculateEggsNameSerializer(
                BaseDealEggsModel.objects.filter(is_active=True, status=2)
                .select_related(
                    "seller",
                    "buyer",
                    "owner",
                    "seller__requisites",
                    "buyer__requisites",
                    "comment_json",
                    "seller__manager",
                    "buyer__manager",
                    "additional_expense",
                    "current_logic",
                    "current_logic__requisites",
                    "documents",
                    "documents__origins",
                    "application_from_buyer",
                    "application_from_seller",
                    "application_from_buyer__owner",
                    "application_from_seller__owner",
                )
                .annotate(
                    sebes_plus=Case(
                        When(
                            Q(stock_deal=True),
                            then=(
                                (
                                    F("additional_expense__logic_pay")
                                    + F("additional_expense__bonus")
                                    + F("additional_expense__expense_total")
                                    + F("delivery_cost")
                                )
                                /
                                # delim na obshee kolvo
                                (
                                    F("cB_white")
                                    + F("cB_cream")
                                    + F("cB_brown")
                                    + F("c0_white")
                                    + F("c0_cream")
                                    + F("c0_brown")
                                    + F("c1_white")
                                    + F("c1_cream")
                                    + F("c1_brown")
                                    + F("c2_white")
                                    + F("c2_cream")
                                    + F("c2_brown")
                                    + F("c3_white")
                                    + F("c3_cream")
                                    + F("c3_brown")
                                    + F("dirt")
                                    + F("dirt_nasechka")
                                )
                                * 10
                            ),
                        ),
                        default=Value(0),
                        output_field=FloatField(),
                    ),
                    sum_seller_orm=F("cB_white") / 10 * F("seller_cB_white_cost")
                    + F("cB_cream") / 10 * F("seller_cB_cream_cost")
                    + F("cB_brown") / 10 * F("seller_cB_brown_cost")
                    + F("c0_white") / 10 * F("seller_c0_white_cost")
                    + F("c0_cream") / 10 * F("seller_c0_cream_cost")
                    + F("c0_brown") / 10 * F("seller_c0_brown_cost")
                    + F("c1_white") / 10 * F("seller_c1_white_cost")
                    + F("c1_cream") / 10 * F("seller_c1_cream_cost")
                    + F("c1_brown") / 10 * F("seller_c1_brown_cost")
                    + F("c2_white") / 10 * F("seller_c2_white_cost")
                    + F("c2_cream") / 10 * F("seller_c2_cream_cost")
                    + F("c2_brown") / 10 * F("seller_c2_brown_cost")
                    + F("c3_white") / 10 * F("seller_c3_white_cost")
                    + F("c3_cream") / 10 * F("seller_c3_cream_cost")
                    + F("c3_brown") / 10 * F("seller_c3_brown_cost")
                    + F("dirt") / 10 * F("seller_dirt_cost")
                    + F("dirt_nasechka") / 10 * F("seller_dirt_nasechka_cost"),
                    sum_buyer_orm=F("cB_white") / 10 * F("buyer_cB_white_cost")
                    + F("cB_cream") / 10 * F("buyer_cB_cream_cost")
                    + F("cB_brown") / 10 * F("buyer_cB_brown_cost")
                    + F("c0_white") / 10 * F("buyer_c0_white_cost")
                    + F("c0_cream") / 10 * F("buyer_c0_cream_cost")
                    + F("c0_brown") / 10 * F("buyer_c0_brown_cost")
                    + F("c1_white") / 10 * F("buyer_c1_white_cost")
                    + F("c1_cream") / 10 * F("buyer_c1_cream_cost")
                    + F("c1_brown") / 10 * F("buyer_c1_brown_cost")
                    + F("c2_white") / 10 * F("buyer_c2_white_cost")
                    + F("c2_cream") / 10 * F("buyer_c2_cream_cost")
                    + F("c2_brown") / 10 * F("buyer_c2_brown_cost")
                    + F("c3_white") / 10 * F("buyer_c3_white_cost")
                    + F("c3_cream") / 10 * F("buyer_c3_cream_cost")
                    + F("c3_brown") / 10 * F("buyer_c3_brown_cost")
                    + F("dirt") / 10 * F("buyer_dirt_cost")
                    + F("dirt_nasechka") / 10 * F("buyer_dirt_nasechka_cost"),
                    seller_manager_orm=F("seller__manager__username"),
                    buyer_manager_orm=F("buyer__manager__username"),
                    application_from_seller_orm=F(
                        "application_from_seller__owner__username"
                    ),
                    application_from_buyer_orm=F(
                        "application_from_buyer__owner__username"
                    ),
                    owner_name_orm=F("owner__username"),
                    seller_name_orm=F("seller__requisites__name"),
                    buyer_name_orm=F("buyer__requisites__name"),
                    expense_total_orm=F("additional_expense__expense_total"),
                    expense_bonus_orm=F("additional_expense__bonus"),
                    expense_detail_json_orm=F(
                        "additional_expense__expense_detail_json"
                    ),
                    expense_logic_pay_orm=F("additional_expense__logic_pay"),
                    expense_logic_name_orm=F("additional_expense__logic_name"),
                    logic_inn_orm=F("current_logic__inn"),
                    logic_name_orm=F("current_logic__requisites__name"),
                ),
                many=True,
            )
            return conf_calc_orm_request

        case 3:
            base_deal_orm_request = BaseDealEggsNameSerializer(
                BaseDealEggsModel.objects.filter(is_active=True, status=3)
                .select_related(
                    "seller",
                    "buyer",
                    "owner",
                    "seller__requisites",
                    "buyer__requisites",
                    "comment_json",
                    "seller__manager",
                    "buyer__manager",
                    "additional_expense",
                    "current_logic",
                    "current_logic__requisites",
                    "documents",
                    "documents__penalty_log",
                    "documents__origins",
                    "application_from_buyer",
                    "application_from_seller",
                    "application_from_buyer__owner",
                    "application_from_seller__owner",
                )
                .annotate(
                    overdue_days_buyer=Case(
                        When(
                            Q(deal_buyer_pay_amount__lt=0)
                            & Q(deal_status__gt=9)
                            & Q(payback_day_for_buyer__lt=Now()),
                            then=RawSQL(
                                "EXTRACT(EPOCH FROM (NOW() - payback_day_for_buyer)) / 86400",
                                [],
                            ),
                        ),
                        default=Value(0),
                        output_field=IntegerField(),
                    ),
                    sebes_plus=Case(
                        When(
                            Q(stock_deal=True),
                            then=(
                                (
                                    F("additional_expense__logic_pay")
                                    + F("additional_expense__bonus")
                                    + F("additional_expense__expense_total")
                                    + F("delivery_cost")
                                )
                                /
                                # delim na obshee kolvo
                                (
                                    F("cB_white")
                                    + F("cB_cream")
                                    + F("cB_brown")
                                    + F("c0_white")
                                    + F("c0_cream")
                                    + F("c0_brown")
                                    + F("c1_white")
                                    + F("c1_cream")
                                    + F("c1_brown")
                                    + F("c2_white")
                                    + F("c2_cream")
                                    + F("c2_brown")
                                    + F("c3_white")
                                    + F("c3_cream")
                                    + F("c3_brown")
                                    + F("dirt")
                                    + F("dirt_nasechka")
                                )
                                * 10
                            ),
                        ),
                        default=Value(0),
                        output_field=FloatField(),
                    ),
                    payment_logic_percent_orm=Case(
                        When(
                            ~Q(logic_our_debt_UPD=0),
                            then=(
                                (F("logic_our_debt_UPD") + F("logic_our_pay_amount"))
                                / (F("logic_our_debt_UPD") / 100)
                            ),
                        ),
                        When(
                            ~Q(logic_our_debt_for_app_contract=0)
                            & Q(logic_our_debt_UPD=0),
                            then=(
                                (
                                    F("logic_our_debt_for_app_contract")
                                    + F("logic_our_pay_amount")
                                )
                                / (F("logic_our_debt_for_app_contract") / 100)
                            ),
                        ),
                        When(
                            ~Q(logic_our_debt_for_app_contract=0)
                            & Q(logic_our_debt_UPD=0)
                            & Q(deal_status__lt=2),
                            then=0,  # TODO test it
                        ),
                        default=Value(0),
                        output_field=IntegerField(),
                    ),
                    sum_seller_orm=F("cB_white") / 10 * F("seller_cB_white_cost")
                    + F("cB_cream") / 10 * F("seller_cB_cream_cost")
                    + F("cB_brown") / 10 * F("seller_cB_brown_cost")
                    + F("c0_white") / 10 * F("seller_c0_white_cost")
                    + F("c0_cream") / 10 * F("seller_c0_cream_cost")
                    + F("c0_brown") / 10 * F("seller_c0_brown_cost")
                    + F("c1_white") / 10 * F("seller_c1_white_cost")
                    + F("c1_cream") / 10 * F("seller_c1_cream_cost")
                    + F("c1_brown") / 10 * F("seller_c1_brown_cost")
                    + F("c2_white") / 10 * F("seller_c2_white_cost")
                    + F("c2_cream") / 10 * F("seller_c2_cream_cost")
                    + F("c2_brown") / 10 * F("seller_c2_brown_cost")
                    + F("c3_white") / 10 * F("seller_c3_white_cost")
                    + F("c3_cream") / 10 * F("seller_c3_cream_cost")
                    + F("c3_brown") / 10 * F("seller_c3_brown_cost")
                    + F("dirt") / 10 * F("seller_dirt_cost")
                    + F("dirt_nasechka") / 10 * F("seller_dirt_nasechka_cost"),
                    sum_buyer_orm=F("cB_white") / 10 * F("buyer_cB_white_cost")
                    + F("cB_cream") / 10 * F("buyer_cB_cream_cost")
                    + F("cB_brown") / 10 * F("buyer_cB_brown_cost")
                    + F("c0_white") / 10 * F("buyer_c0_white_cost")
                    + F("c0_cream") / 10 * F("buyer_c0_cream_cost")
                    + F("c0_brown") / 10 * F("buyer_c0_brown_cost")
                    + F("c1_white") / 10 * F("buyer_c1_white_cost")
                    + F("c1_cream") / 10 * F("buyer_c1_cream_cost")
                    + F("c1_brown") / 10 * F("buyer_c1_brown_cost")
                    + F("c2_white") / 10 * F("buyer_c2_white_cost")
                    + F("c2_cream") / 10 * F("buyer_c2_cream_cost")
                    + F("c2_brown") / 10 * F("buyer_c2_brown_cost")
                    + F("c3_white") / 10 * F("buyer_c3_white_cost")
                    + F("c3_cream") / 10 * F("buyer_c3_cream_cost")
                    + F("c3_brown") / 10 * F("buyer_c3_brown_cost")
                    + F("dirt") / 10 * F("buyer_dirt_cost")
                    + F("dirt_nasechka") / 10 * F("buyer_dirt_nasechka_cost"),
                    seller_manager_orm=F("seller__manager__username"),
                    buyer_manager_orm=F("buyer__manager__username"),
                    application_from_seller_orm=F(
                        "application_from_seller__owner__username"
                    ),
                    application_from_buyer_orm=F(
                        "application_from_buyer__owner__username"
                    ),
                    owner_name_orm=F("owner__username"),
                    seller_name_orm=F("seller__requisites__name"),
                    buyer_name_orm=F("buyer__requisites__name"),
                    expense_total_orm=F("additional_expense__expense_total"),
                    expense_bonus_orm=F("additional_expense__bonus"),
                    expense_detail_json_orm=F(
                        "additional_expense__expense_detail_json"
                    ),
                    expense_logic_pay_orm=F("additional_expense__logic_pay"),
                    expense_logic_name_orm=F("additional_expense__logic_name"),
                    logic_inn_orm=F("current_logic__inn"),
                    logic_name_orm=F("current_logic__requisites__name"),
                    mailing_status_orm=F("documents__penalty_log__status"),
                ),
                many=True,
            )
            return base_deal_orm_request

        case 4:
            comp_base_deal_orm_request = BaseCompDealEggsNameSerializer(
                BaseDealEggsModel.objects.filter(is_active=True, status=4)
                .select_related(
                    "seller",
                    "buyer",
                    "owner",
                    "seller__requisites",
                    "buyer__requisites",
                    "comment_json",
                    "seller__manager",
                    "buyer__manager",
                    "additional_expense",
                    "current_logic",
                    "current_logic__requisites",
                    "documents",
                    "documents__origins",
                    "application_from_buyer",
                    "application_from_seller",
                    "application_from_buyer__owner",
                    "application_from_seller__owner",
                )
                .annotate(
                    sebes_plus=Case(
                        When(
                            Q(stock_deal=True),
                            then=(
                                (
                                    F("additional_expense__logic_pay")
                                    + F("additional_expense__bonus")
                                    + F("additional_expense__expense_total")
                                    + F("delivery_cost")
                                )
                                /
                                # delim na obshee kolvo
                                (
                                    F("cB_white")
                                    + F("cB_cream")
                                    + F("cB_brown")
                                    + F("c0_white")
                                    + F("c0_cream")
                                    + F("c0_brown")
                                    + F("c1_white")
                                    + F("c1_cream")
                                    + F("c1_brown")
                                    + F("c2_white")
                                    + F("c2_cream")
                                    + F("c2_brown")
                                    + F("c3_white")
                                    + F("c3_cream")
                                    + F("c3_brown")
                                    + F("dirt")
                                    + F("dirt_nasechka")
                                )
                                * 10
                            ),
                        ),
                        default=Value(0),
                        output_field=FloatField(),
                    ),
                    payment_logic_percent_orm=Case(
                        When(
                            ~Q(logic_our_debt_UPD=0),
                            then=(
                                (F("logic_our_debt_UPD") + F("logic_our_pay_amount"))
                                / (F("logic_our_debt_UPD") / 100)
                            ),
                        ),
                        When(
                            ~Q(logic_our_debt_for_app_contract=0)
                            & Q(logic_our_debt_UPD=0),
                            then=(
                                (
                                    F("logic_our_debt_for_app_contract")
                                    + F("logic_our_pay_amount")
                                )
                                / (F("logic_our_debt_for_app_contract") / 100)
                            ),
                        ),
                        default=Value(0),
                        output_field=IntegerField(),
                    ),
                    sum_seller_orm=F("cB_white") / 10 * F("seller_cB_white_cost")
                    + F("cB_cream") / 10 * F("seller_cB_cream_cost")
                    + F("cB_brown") / 10 * F("seller_cB_brown_cost")
                    + F("c0_white") / 10 * F("seller_c0_white_cost")
                    + F("c0_cream") / 10 * F("seller_c0_cream_cost")
                    + F("c0_brown") / 10 * F("seller_c0_brown_cost")
                    + F("c1_white") / 10 * F("seller_c1_white_cost")
                    + F("c1_cream") / 10 * F("seller_c1_cream_cost")
                    + F("c1_brown") / 10 * F("seller_c1_brown_cost")
                    + F("c2_white") / 10 * F("seller_c2_white_cost")
                    + F("c2_cream") / 10 * F("seller_c2_cream_cost")
                    + F("c2_brown") / 10 * F("seller_c2_brown_cost")
                    + F("c3_white") / 10 * F("seller_c3_white_cost")
                    + F("c3_cream") / 10 * F("seller_c3_cream_cost")
                    + F("c3_brown") / 10 * F("seller_c3_brown_cost")
                    + F("dirt") / 10 * F("seller_dirt_cost")
                    + F("dirt_nasechka") / 10 * F("seller_dirt_nasechka_cost"),
                    sum_buyer_orm=F("cB_white") / 10 * F("buyer_cB_white_cost")
                    + F("cB_cream") / 10 * F("buyer_cB_cream_cost")
                    + F("cB_brown") / 10 * F("buyer_cB_brown_cost")
                    + F("c0_white") / 10 * F("buyer_c0_white_cost")
                    + F("c0_cream") / 10 * F("buyer_c0_cream_cost")
                    + F("c0_brown") / 10 * F("buyer_c0_brown_cost")
                    + F("c1_white") / 10 * F("buyer_c1_white_cost")
                    + F("c1_cream") / 10 * F("buyer_c1_cream_cost")
                    + F("c1_brown") / 10 * F("buyer_c1_brown_cost")
                    + F("c2_white") / 10 * F("buyer_c2_white_cost")
                    + F("c2_cream") / 10 * F("buyer_c2_cream_cost")
                    + F("c2_brown") / 10 * F("buyer_c2_brown_cost")
                    + F("c3_white") / 10 * F("buyer_c3_white_cost")
                    + F("c3_cream") / 10 * F("buyer_c3_cream_cost")
                    + F("c3_brown") / 10 * F("buyer_c3_brown_cost")
                    + F("dirt") / 10 * F("buyer_dirt_cost")
                    + F("dirt_nasechka") / 10 * F("buyer_dirt_nasechka_cost"),
                    seller_manager_orm=F("seller__manager__username"),
                    buyer_manager_orm=F("buyer__manager__username"),
                    application_from_seller_orm=F(
                        "application_from_seller__owner__username"
                    ),
                    application_from_buyer_orm=F(
                        "application_from_buyer__owner__username"
                    ),
                    owner_name_orm=F("owner__username"),
                    seller_name_orm=F("seller__requisites__name"),
                    buyer_name_orm=F("buyer__requisites__name"),
                    expense_total_orm=F("additional_expense__expense_total"),
                    expense_bonus_orm=F("additional_expense__bonus"),
                    expense_detail_json_orm=F(
                        "additional_expense__expense_detail_json"
                    ),
                    expense_logic_pay_orm=F("additional_expense__logic_pay"),
                    expense_logic_name_orm=F("additional_expense__logic_name"),
                    logic_inn_orm=F("current_logic__inn"),
                    logic_name_orm=F("current_logic__requisites__name"),
                ),
                many=True,
            )
            return comp_base_deal_orm_request

        case _:
            raise custom_error("wrong status in get_base_deal_orm_request", 433)


def get_base_deal_orm_request_param(
    base_deal_status: int,
    model_pk: int,
) -> (
    CalculateEggsNamesSerializer
    | ConfirmedCalculateEggsNameSerializer
    | BaseDealEggsNameSerializer
    | BaseCompDealEggsNameSerializer
    | None
):
    """
    ОРМ запросы с подсчетом сумм, для конкретной модели
    """
    try:
        match base_deal_status:
            case 1:
                calc_orm_request = CalculateEggsNamesSerializer(
                    BaseDealEggsModel.objects.filter(pk=model_pk)
                    .select_related(
                        "seller",
                        "buyer",
                        "owner",
                        "seller__requisites",
                        "buyer__requisites",
                        "comment_json",
                        "seller__manager",
                        "buyer__manager",
                        "additional_expense",
                        "documents",
                        "documents__origins",
                        "application_from_buyer",
                        "application_from_seller",
                        "application_from_buyer__owner",
                        "application_from_seller__owner",
                    )
                    .annotate(
                        sum_seller_orm=F("cB_white") / 10 * F("seller_cB_white_cost")
                        + F("cB_cream") / 10 * F("seller_cB_cream_cost")
                        + F("cB_brown") / 10 * F("seller_cB_brown_cost")
                        + F("c0_white") / 10 * F("seller_c0_white_cost")
                        + F("c0_cream") / 10 * F("seller_c0_cream_cost")
                        + F("c0_brown") / 10 * F("seller_c0_brown_cost")
                        + F("c1_white") / 10 * F("seller_c1_white_cost")
                        + F("c1_cream") / 10 * F("seller_c1_cream_cost")
                        + F("c1_brown") / 10 * F("seller_c1_brown_cost")
                        + F("c2_white") / 10 * F("seller_c2_white_cost")
                        + F("c2_cream") / 10 * F("seller_c2_cream_cost")
                        + F("c2_brown") / 10 * F("seller_c2_brown_cost")
                        + F("c3_white") / 10 * F("seller_c3_white_cost")
                        + F("c3_cream") / 10 * F("seller_c3_cream_cost")
                        + F("c3_brown") / 10 * F("seller_c3_brown_cost")
                        + F("dirt") / 10 * F("seller_dirt_cost")
                        + F("dirt_nasechka") / 10 * F("seller_dirt_nasechka_cost"),
                        sum_buyer_orm=F("cB_white") / 10 * F("buyer_cB_white_cost")
                        + F("cB_cream") / 10 * F("buyer_cB_cream_cost")
                        + F("cB_brown") / 10 * F("buyer_cB_brown_cost")
                        + F("c0_white") / 10 * F("buyer_c0_white_cost")
                        + F("c0_cream") / 10 * F("buyer_c0_cream_cost")
                        + F("c0_brown") / 10 * F("buyer_c0_brown_cost")
                        + F("c1_white") / 10 * F("buyer_c1_white_cost")
                        + F("c1_cream") / 10 * F("buyer_c1_cream_cost")
                        + F("c1_brown") / 10 * F("buyer_c1_brown_cost")
                        + F("c2_white") / 10 * F("buyer_c2_white_cost")
                        + F("c2_cream") / 10 * F("buyer_c2_cream_cost")
                        + F("c2_brown") / 10 * F("buyer_c2_brown_cost")
                        + F("c3_white") / 10 * F("buyer_c3_white_cost")
                        + F("c3_cream") / 10 * F("buyer_c3_cream_cost")
                        + F("c3_brown") / 10 * F("buyer_c3_brown_cost")
                        + F("dirt") / 10 * F("buyer_dirt_cost")
                        + F("dirt_nasechka") / 10 * F("buyer_dirt_nasechka_cost"),
                        seller_manager_orm=F("seller__manager__username"),
                        buyer_manager_orm=F("buyer__manager__username"),
                        application_from_seller_orm=F(
                            "application_from_seller__owner__username"
                        ),
                        application_from_buyer_orm=F(
                            "application_from_buyer__owner__username"
                        ),
                        owner_name_orm=F("owner__username"),
                        expense_total_orm=F("additional_expense__expense_total"),
                        expense_bonus_orm=F("additional_expense__bonus"),
                        expense_detail_json_orm=F(
                            "additional_expense__expense_detail_json"
                        ),
                        expense_logic_pay_orm=F("additional_expense__logic_pay"),
                        expense_logic_name_orm=F("additional_expense__logic_name"),
                        seller_name_orm=F("seller__requisites__name"),
                        buyer_name_orm=F("buyer__requisites__name"),
                    )
                    .first()
                )
                return calc_orm_request

            case 2:
                conf_calc_orm_request = ConfirmedCalculateEggsNameSerializer(
                    BaseDealEggsModel.objects.filter(pk=model_pk)
                    .select_related(
                        "seller",
                        "buyer",
                        "owner",
                        "seller__requisites",
                        "buyer__requisites",
                        "comment_json",
                        "seller__manager",
                        "buyer__manager",
                        "additional_expense",
                        "current_logic",
                        "current_logic__requisites",
                        "documents",
                        "documents__origins",
                        "application_from_buyer",
                        "application_from_seller",
                        "application_from_buyer__owner",
                        "application_from_seller__owner",
                    )
                    .annotate(
                        sebes_plus=Case(
                            When(
                                Q(stock_deal=True),
                                then=(
                                    (
                                        F("additional_expense__logic_pay")
                                        + F("additional_expense__bonus")
                                        + F("additional_expense__expense_total")
                                        + F("delivery_cost")
                                    )
                                    /
                                    # delim na obshee kolvo
                                    (
                                        F("cB_white")
                                        + F("cB_cream")
                                        + F("cB_brown")
                                        + F("c0_white")
                                        + F("c0_cream")
                                        + F("c0_brown")
                                        + F("c1_white")
                                        + F("c1_cream")
                                        + F("c1_brown")
                                        + F("c2_white")
                                        + F("c2_cream")
                                        + F("c2_brown")
                                        + F("c3_white")
                                        + F("c3_cream")
                                        + F("c3_brown")
                                        + F("dirt")
                                        + F("dirt_nasechka")
                                    )
                                    * 10
                                ),
                            ),
                            default=Value(0),
                            output_field=FloatField(),
                        ),
                        sum_seller_orm=F("cB_white") / 10 * F("seller_cB_white_cost")
                        + F("cB_cream") / 10 * F("seller_cB_cream_cost")
                        + F("cB_brown") / 10 * F("seller_cB_brown_cost")
                        + F("c0_white") / 10 * F("seller_c0_white_cost")
                        + F("c0_cream") / 10 * F("seller_c0_cream_cost")
                        + F("c0_brown") / 10 * F("seller_c0_brown_cost")
                        + F("c1_white") / 10 * F("seller_c1_white_cost")
                        + F("c1_cream") / 10 * F("seller_c1_cream_cost")
                        + F("c1_brown") / 10 * F("seller_c1_brown_cost")
                        + F("c2_white") / 10 * F("seller_c2_white_cost")
                        + F("c2_cream") / 10 * F("seller_c2_cream_cost")
                        + F("c2_brown") / 10 * F("seller_c2_brown_cost")
                        + F("c3_white") / 10 * F("seller_c3_white_cost")
                        + F("c3_cream") / 10 * F("seller_c3_cream_cost")
                        + F("c3_brown") / 10 * F("seller_c3_brown_cost")
                        + F("dirt") / 10 * F("seller_dirt_cost")
                        + F("dirt_nasechka") / 10 * F("seller_dirt_nasechka_cost"),
                        sum_buyer_orm=F("cB_white") / 10 * F("buyer_cB_white_cost")
                        + F("cB_cream") / 10 * F("buyer_cB_cream_cost")
                        + F("cB_brown") / 10 * F("buyer_cB_brown_cost")
                        + F("c0_white") / 10 * F("buyer_c0_white_cost")
                        + F("c0_cream") / 10 * F("buyer_c0_cream_cost")
                        + F("c0_brown") / 10 * F("buyer_c0_brown_cost")
                        + F("c1_white") / 10 * F("buyer_c1_white_cost")
                        + F("c1_cream") / 10 * F("buyer_c1_cream_cost")
                        + F("c1_brown") / 10 * F("buyer_c1_brown_cost")
                        + F("c2_white") / 10 * F("buyer_c2_white_cost")
                        + F("c2_cream") / 10 * F("buyer_c2_cream_cost")
                        + F("c2_brown") / 10 * F("buyer_c2_brown_cost")
                        + F("c3_white") / 10 * F("buyer_c3_white_cost")
                        + F("c3_cream") / 10 * F("buyer_c3_cream_cost")
                        + F("c3_brown") / 10 * F("buyer_c3_brown_cost")
                        + F("dirt") / 10 * F("buyer_dirt_cost")
                        + F("dirt_nasechka") / 10 * F("buyer_dirt_nasechka_cost"),
                        seller_manager_orm=F("seller__manager__username"),
                        buyer_manager_orm=F("buyer__manager__username"),
                        application_from_seller_orm=F(
                            "application_from_seller__owner__username"
                        ),
                        application_from_buyer_orm=F(
                            "application_from_buyer__owner__username"
                        ),
                        owner_name_orm=F("owner__username"),
                        seller_name_orm=F("seller__requisites__name"),
                        buyer_name_orm=F("buyer__requisites__name"),
                        expense_bonus_orm=F("additional_expense__bonus"),
                        expense_total_orm=F("additional_expense__expense_total"),
                        expense_detail_json_orm=F(
                            "additional_expense__expense_detail_json"
                        ),
                        expense_logic_pay_orm=F("additional_expense__logic_pay"),
                        expense_logic_name_orm=F("additional_expense__logic_name"),
                        logic_inn_orm=F("current_logic__inn"),
                        logic_name_orm=F("current_logic__requisites__name"),
                    )
                    .first()
                )
                return conf_calc_orm_request

            case 3:
                result = (
                    BaseDealEggsModel.objects.filter(pk=model_pk)
                    .select_related(
                        "seller",
                        "buyer",
                        "owner",
                        "seller__requisites",
                        "buyer__requisites",
                        "additional_expense",
                        "comment_json",
                        "seller__manager",
                        "buyer__manager",
                        "current_logic",
                        "current_logic__requisites",
                        "documents",
                        "documents__penalty_log",
                        "documents__origins",
                        "application_from_buyer",
                        "application_from_seller",
                        "application_from_buyer__owner",
                        "application_from_seller__owner",
                    )
                    .annotate(
                        overdue_days_buyer=Case(
                            When(
                                Q(deal_buyer_pay_amount__lt=0)
                                & Q(deal_status__gt=9)
                                & Q(payback_day_for_buyer__lt=Now()),
                                then=RawSQL(
                                    "EXTRACT(EPOCH FROM (NOW() - payback_day_for_buyer)) / 86400",
                                    [],
                                ),
                            ),
                            default=Value(0),
                            output_field=IntegerField(),
                        ),
                        sebes_plus=Case(
                            When(
                                Q(stock_deal=True),
                                then=(
                                    (
                                        F("additional_expense__logic_pay")
                                        + F("additional_expense__bonus")
                                        + F("additional_expense__expense_total")
                                        + F("delivery_cost")
                                    )
                                    /
                                    # delim na obshee kolvo
                                    (
                                        F("cB_white")
                                        + F("cB_cream")
                                        + F("cB_brown")
                                        + F("c0_white")
                                        + F("c0_cream")
                                        + F("c0_brown")
                                        + F("c1_white")
                                        + F("c1_cream")
                                        + F("c1_brown")
                                        + F("c2_white")
                                        + F("c2_cream")
                                        + F("c2_brown")
                                        + F("c3_white")
                                        + F("c3_cream")
                                        + F("c3_brown")
                                        + F("dirt")
                                        + F("dirt_nasechka")
                                    )
                                    * 10
                                ),
                            ),
                            default=Value(0),
                            output_field=FloatField(),
                        ),
                        payment_logic_percent_orm=Case(
                            When(
                                ~Q(logic_our_debt_UPD=0),
                                then=(
                                    (
                                        F("logic_our_debt_UPD")
                                        + F("logic_our_pay_amount")
                                    )
                                    / (F("logic_our_debt_UPD") / 100)
                                ),
                            ),
                            When(
                                ~Q(logic_our_debt_for_app_contract=0)
                                & Q(logic_our_debt_UPD=0),
                                then=(
                                    (
                                        F("logic_our_debt_for_app_contract")
                                        + F("logic_our_pay_amount")
                                    )
                                    / (F("logic_our_debt_for_app_contract") / 100)
                                ),
                            ),
                            default=Value(0),
                            output_field=IntegerField(),
                        ),
                        sum_seller_orm=F("cB_white") / 10 * F("seller_cB_white_cost")
                        + F("cB_cream") / 10 * F("seller_cB_cream_cost")
                        + F("cB_brown") / 10 * F("seller_cB_brown_cost")
                        + F("c0_white") / 10 * F("seller_c0_white_cost")
                        + F("c0_cream") / 10 * F("seller_c0_cream_cost")
                        + F("c0_brown") / 10 * F("seller_c0_brown_cost")
                        + F("c1_white") / 10 * F("seller_c1_white_cost")
                        + F("c1_cream") / 10 * F("seller_c1_cream_cost")
                        + F("c1_brown") / 10 * F("seller_c1_brown_cost")
                        + F("c2_white") / 10 * F("seller_c2_white_cost")
                        + F("c2_cream") / 10 * F("seller_c2_cream_cost")
                        + F("c2_brown") / 10 * F("seller_c2_brown_cost")
                        + F("c3_white") / 10 * F("seller_c3_white_cost")
                        + F("c3_cream") / 10 * F("seller_c3_cream_cost")
                        + F("c3_brown") / 10 * F("seller_c3_brown_cost")
                        + F("dirt") / 10 * F("seller_dirt_cost")
                        + F("dirt_nasechka") / 10 * F("seller_dirt_nasechka_cost"),
                        sum_buyer_orm=F("cB_white") / 10 * F("buyer_cB_white_cost")
                        + F("cB_cream") / 10 * F("buyer_cB_cream_cost")
                        + F("cB_brown") / 10 * F("buyer_cB_brown_cost")
                        + F("c0_white") / 10 * F("buyer_c0_white_cost")
                        + F("c0_cream") / 10 * F("buyer_c0_cream_cost")
                        + F("c0_brown") / 10 * F("buyer_c0_brown_cost")
                        + F("c1_white") / 10 * F("buyer_c1_white_cost")
                        + F("c1_cream") / 10 * F("buyer_c1_cream_cost")
                        + F("c1_brown") / 10 * F("buyer_c1_brown_cost")
                        + F("c2_white") / 10 * F("buyer_c2_white_cost")
                        + F("c2_cream") / 10 * F("buyer_c2_cream_cost")
                        + F("c2_brown") / 10 * F("buyer_c2_brown_cost")
                        + F("c3_white") / 10 * F("buyer_c3_white_cost")
                        + F("c3_cream") / 10 * F("buyer_c3_cream_cost")
                        + F("c3_brown") / 10 * F("buyer_c3_brown_cost")
                        + F("dirt") / 10 * F("buyer_dirt_cost")
                        + F("dirt_nasechka") / 10 * F("buyer_dirt_nasechka_cost"),
                        seller_manager_orm=F("seller__manager__username"),
                        buyer_manager_orm=F("buyer__manager__username"),
                        application_from_seller_orm=F(
                            "application_from_seller__owner__username"
                        ),
                        application_from_buyer_orm=F(
                            "application_from_buyer__owner__username"
                        ),
                        owner_name_orm=F("owner__username"),
                        seller_name_orm=F("seller__requisites__name"),
                        buyer_name_orm=F("buyer__requisites__name"),
                        expense_bonus_orm=F("additional_expense__bonus"),
                        expense_total_orm=F("additional_expense__expense_total"),
                        expense_detail_json_orm=F(
                            "additional_expense__expense_detail_json"
                        ),
                        expense_logic_pay_orm=F("additional_expense__logic_pay"),
                        expense_logic_name_orm=F("additional_expense__logic_name"),
                        logic_inn_orm=F("current_logic__inn"),
                        logic_name_orm=F("current_logic__requisites__name"),
                        mailing_status_orm=F("documents__penalty_log__status"),
                    )
                )
                if result.first():
                    return BaseDealEggsNameSerializer(result.first())
                else:
                    return None

            case 4:
                result = (
                    BaseDealEggsModel.objects.filter(pk=model_pk)
                    .select_related(
                        "seller",
                        "buyer",
                        "owner",
                        "seller__requisites",
                        "buyer__requisites",
                        "additional_expense",
                        "comment_json",
                        "seller__manager",
                        "buyer__manager",
                        "current_logic",
                        "current_logic__requisites",
                        "documents",
                        "documents__origins",
                        "application_from_buyer",
                        "application_from_seller",
                        "application_from_buyer__owner",
                        "application_from_seller__owner",
                    )
                    .annotate(
                        sebes_plus=Case(
                            When(
                                Q(stock_deal=True),
                                then=(
                                    (
                                        F("additional_expense__logic_pay")
                                        + F("additional_expense__bonus")
                                        + F("additional_expense__expense_total")
                                        + F("delivery_cost")
                                    )
                                    /
                                    # delim na obshee kolvo
                                    (
                                        F("cB_white")
                                        + F("cB_cream")
                                        + F("cB_brown")
                                        + F("c0_white")
                                        + F("c0_cream")
                                        + F("c0_brown")
                                        + F("c1_white")
                                        + F("c1_cream")
                                        + F("c1_brown")
                                        + F("c2_white")
                                        + F("c2_cream")
                                        + F("c2_brown")
                                        + F("c3_white")
                                        + F("c3_cream")
                                        + F("c3_brown")
                                        + F("dirt")
                                        + F("dirt_nasechka")
                                    )
                                    * 10
                                ),
                            ),
                            default=Value(0),
                            output_field=FloatField(),
                        ),
                        payment_logic_percent_orm=Case(
                            When(
                                ~Q(logic_our_debt_UPD=0),
                                then=(
                                    (
                                        F("logic_our_debt_UPD")
                                        + F("logic_our_pay_amount")
                                    )
                                    / (F("logic_our_debt_UPD") / 100)
                                ),
                            ),
                            When(
                                ~Q(logic_our_debt_for_app_contract=0)
                                & Q(logic_our_debt_UPD=0),
                                then=(
                                    (
                                        F("logic_our_debt_for_app_contract")
                                        + F("logic_our_pay_amount")
                                    )
                                    / (F("logic_our_debt_for_app_contract") / 100)
                                ),
                            ),
                            default=Value(0),
                            output_field=IntegerField(),
                        ),
                        sum_seller_orm=F("cB_white") / 10 * F("seller_cB_white_cost")
                        + F("cB_cream") / 10 * F("seller_cB_cream_cost")
                        + F("cB_brown") / 10 * F("seller_cB_brown_cost")
                        + F("c0_white") / 10 * F("seller_c0_white_cost")
                        + F("c0_cream") / 10 * F("seller_c0_cream_cost")
                        + F("c0_brown") / 10 * F("seller_c0_brown_cost")
                        + F("c1_white") / 10 * F("seller_c1_white_cost")
                        + F("c1_cream") / 10 * F("seller_c1_cream_cost")
                        + F("c1_brown") / 10 * F("seller_c1_brown_cost")
                        + F("c2_white") / 10 * F("seller_c2_white_cost")
                        + F("c2_cream") / 10 * F("seller_c2_cream_cost")
                        + F("c2_brown") / 10 * F("seller_c2_brown_cost")
                        + F("c3_white") / 10 * F("seller_c3_white_cost")
                        + F("c3_cream") / 10 * F("seller_c3_cream_cost")
                        + F("c3_brown") / 10 * F("seller_c3_brown_cost")
                        + F("dirt") / 10 * F("seller_dirt_cost")
                        + F("dirt_nasechka") / 10 * F("seller_dirt_nasechka_cost"),
                        sum_buyer_orm=F("cB_white") / 10 * F("buyer_cB_white_cost")
                        + F("cB_cream") / 10 * F("buyer_cB_cream_cost")
                        + F("cB_brown") / 10 * F("buyer_cB_brown_cost")
                        + F("c0_white") / 10 * F("buyer_c0_white_cost")
                        + F("c0_cream") / 10 * F("buyer_c0_cream_cost")
                        + F("c0_brown") / 10 * F("buyer_c0_brown_cost")
                        + F("c1_white") / 10 * F("buyer_c1_white_cost")
                        + F("c1_cream") / 10 * F("buyer_c1_cream_cost")
                        + F("c1_brown") / 10 * F("buyer_c1_brown_cost")
                        + F("c2_white") / 10 * F("buyer_c2_white_cost")
                        + F("c2_cream") / 10 * F("buyer_c2_cream_cost")
                        + F("c2_brown") / 10 * F("buyer_c2_brown_cost")
                        + F("c3_white") / 10 * F("buyer_c3_white_cost")
                        + F("c3_cream") / 10 * F("buyer_c3_cream_cost")
                        + F("c3_brown") / 10 * F("buyer_c3_brown_cost")
                        + F("dirt") / 10 * F("buyer_dirt_cost")
                        + F("dirt_nasechka") / 10 * F("buyer_dirt_nasechka_cost"),
                        seller_manager_orm=F("seller__manager__username"),
                        buyer_manager_orm=F("buyer__manager__username"),
                        application_from_seller_orm=F(
                            "application_from_seller__owner__username"
                        ),
                        application_from_buyer_orm=F(
                            "application_from_buyer__owner__username"
                        ),
                        owner_name_orm=F("owner__username"),
                        seller_name_orm=F("seller__requisites__name"),
                        buyer_name_orm=F("buyer__requisites__name"),
                        expense_bonus_orm=F("additional_expense__bonus"),
                        expense_total_orm=F("additional_expense__expense_total"),
                        expense_detail_json_orm=F(
                            "additional_expense__expense_detail_json"
                        ),
                        expense_logic_pay_orm=F("additional_expense__logic_pay"),
                        expense_logic_name_orm=F("additional_expense__logic_name"),
                        logic_inn_orm=F("current_logic__inn"),
                        logic_name_orm=F("current_logic__requisites__name"),
                    )
                )
                if result.first():
                    return BaseCompDealEggsNameSerializer(result.first())
                else:
                    return None

            case _:
                raise custom_error("wrong status in get_base_deal_orm_request", 433)

    except ObjectDoesNotExist as e:
        raise custom_error(f"error model pk in ws get_models param {e}", 433)
