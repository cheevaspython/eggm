from dataclasses import dataclass
from typing import Any


@dataclass(slots=True)
class OneStat:
    """
    """
    total_amount: float
    # total_query: QuerySet[BaseDealEggsModel] | None
    total_query: Any

    def __getitem__(self, item):
        return getattr(self, item)


@dataclass(slots=True)
class PrepayStat(OneStat):
    """
    """
    total_app_amount: float
    total_app_query: list


@dataclass(slots=True)
class SergeyDataClass:
    """
    """
    prepay: dict
    in_product: dict
    post_pay: dict
    delay_pay: dict

    def __getitem__(self, item):
        return getattr(self, item)


@dataclass(slots=True)
class AdditionalStatsDeals:
    """
    """
    deal_id: int
    deal_actual_unloading_date: str
    expense_json: dict

    def __getitem__(self, item):
        return getattr(self, item)


@dataclass(slots=True)
class AdditionalStats:
    """
    """
    inn: str
    name: str
    client_type: str
    expenses: float
    payed_expenses: float
    deals: list[dict]

    def __getitem__(self, item):
        return getattr(self, item)
