from datetime import date

from django.db.models import F, Q, Case, ExpressionWrapper, FloatField, Value, When
from django.db.models.functions import Round
from django.db.models import QuerySet

from product_eggs.models.base_deal import BaseDealEggsModel


def get_deals_for_salary(
    start_date: date,
    end_date: date,
) -> QuerySet[BaseDealEggsModel]:
    deals_in_period = (
        BaseDealEggsModel.objects.filter(Q(status=3) | Q(status=4))
        .select_related(
            "seller",
            "seller__requisites",
            "buyer",
            "buyer__requisites",
            "additional_expense",
            "entity",
        )
        .filter(
            Q(actual_unloading_date__gte=start_date)
            & Q(actual_unloading_date__lte=end_date)
        )
        .annotate(
            seller_salary=F("margin") * 0.05,
            buyer_salary=F("margin") * 0.05,
            manager_salary=F("margin") * 0.05,
        )
        .annotate(
            seller_name=F("seller__requisites__name"),
            buyer_name=F("buyer__requisites__name"),
            expense_bonus=F("additional_expense__bonus"),
        )
        .annotate(
            cash_bonus=Case(
                When(
                    cash=True,
                    then=Round(
                        ExpressionWrapper(
                            F("deal_buyer_debt_UPD") / 200 / 14.5,
                            output_field=FloatField(),
                        ),
                        precision=2,
                    ),
                ),
                default=Value(0),
                output_field=FloatField(),
            )
        )
        .values(
            "id",
            "documents_id",
            "deal_our_pay_amount",
            "deal_our_debt_UPD",
            "deal_buyer_pay_amount",
            "logic_our_pay_amount",
            "deal_status",
            "cash_bonus",
            "seller",
            "buyer",
            "entity",
            "seller__manager",
            "buyer__manager",
            "deal_director",
            "is_active",
            "status",
            "margin",
            "cash",
            "actual_loading_date",
            "actual_unloading_date",
            "deal_buyer_debt_UPD",
            "seller_salary",
            "buyer_salary",
            "manager_salary",
            "payback_day_for_buyer",
            "id_from_1c",
            "postponement_pay_for_buyer",
            "delivery_date_to_buyer",
            "seller_name",
            "buyer_name",
            "expense_bonus",
            "close_deal_date",
        )
    )
    return deals_in_period
