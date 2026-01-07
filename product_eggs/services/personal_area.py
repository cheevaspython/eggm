from collections import OrderedDict, namedtuple
from dataclasses import asdict
from datetime import datetime

from django.db.models import Q, F, Case, When, Value, FloatField, ExpressionWrapper
from django.db.models.functions import Coalesce, Round
from django.db import transaction
from django.db.models.query import QuerySet

from product_eggs.models.base_deal import BaseDealEggsModel
from product_eggs.services.data_class.data_class import IssuedSalaryJson
from product_eggs.services.data_class.data_class_pa import PersonalAreaData
from product_eggs.services.validationerror import custom_error
from product_eggs.models.personal_area import PersonalSalaryBalanceEggs
from product_eggs.tasks.personal_balance_hash_saver import salary_update
from users.models import CustomUser

HashJsonBook = namedtuple("hash_balance", ["hash_amount", "hash_date", "entity"])
DatePayQuantity = namedtuple("date_and_pay", ["date", "pay_quantity"])


class PersonalSalaryBalanceService:
    """
    Принимает 2 даты и менеджера
    Возвращает баланс, сделки и таблицу забранных денег за период
    """

    manager_roles: tuple = ("1", "2", "3", "5")
    month_balance_hash: float = 0
    result_data: dict[str, PersonalAreaData | QuerySet | dict] = dict()

    def __init__(
        self,
        start_date: datetime,
        end_date: datetime,
        manager: CustomUser,
        entitys_data: dict[str, str],
    ):
        self.start_date = start_date
        self.end_date = end_date
        self.manager = manager
        self.entitys_list = entitys_data.values()
        self.manager_balances: QuerySet
        for _, entity_inn in entitys_data.items():
            self.result_data[entity_inn] = PersonalAreaData(
                cur_balance=0,
                period_comp_deals_balance=0,
                period_in_work_deals_balance=0,
            )

    def _check_manager_role(self) -> None:
        if self.manager.role not in self.manager_roles:
            raise custom_error("wrong user role for calc salary", 433)

    def get_all_manager_balances(self):
        self.manager_balances: QuerySet = self.manager.manager_pa.all()
        if not self.manager_balances:
            raise custom_error("manager has no any balance!", 433)

    def _get_cur_salary_balance(
        self,
        entity_inn: str,
    ) -> PersonalSalaryBalanceEggs | None:
        if self.manager_balances:
            return self.manager_balances.filter(entity=entity_inn).first()

    def get_cur_balance_for_date(self) -> None:
        manager_complete_deals_before_startdate = (
            BaseDealEggsModel.objects.filter(Q(status=4))
            .filter(
                Q(seller__manager=self.manager.pk)
                | Q(buyer__manager=self.manager.pk)
                | Q(deal_director=self.manager.pk)
            )
            .select_related(
                "seller",
                "seller__requisites",
                "buyer",
                "buyer__requisites",
                "entity",
            )
            .annotate(
                seller_percent=Case(
                    When(seller__manager=self.manager.pk, then=F("margin") * 0.05),
                ),
                buyer_percent=Case(
                    When(buyer__manager=self.manager.pk, then=F("margin") * 0.05),
                ),
                manager_percent=Case(
                    When(deal_director=self.manager.pk, then=F("margin") * 0.045),
                ),
            )
            .annotate(
                seller_name=F("seller__requisites__name"),
                buyer_name=F("buyer__requisites__name"),
            )
            .annotate(
                manager_bid=ExpressionWrapper(
                    Coalesce(
                        Case(
                            When(seller__manager=self.manager.pk, then=Value(0.05)),
                            default=Value(0),
                            output_field=FloatField(),
                        ),
                        0,
                    )
                    + Coalesce(
                        Case(
                            When(buyer__manager=self.manager.pk, then=Value(0.05)),
                            default=Value(0),
                            output_field=FloatField(),
                        ),
                        0,
                    )
                    + Coalesce(
                        Case(
                            When(deal_director=self.manager.pk, then=Value(0.045)),
                            default=Value(0),
                            output_field=FloatField(),
                        ),
                        0,
                    ),
                    output_field=FloatField(),
                )
                * 100
            )
            .annotate(
                cash_bonus=Case(
                    When(
                        cash=True,
                        then=Round(
                            ExpressionWrapper(
                                F("deal_buyer_debt_UPD")
                                / 200
                                / 14.5
                                * F("manager_bid"),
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
                "manager_bid",
                "seller",
                "buyer",
                "entity",
                "seller__manager",
                "buyer__manager",
                "deal_director",
                "is_active",
                "status",
                "margin",
                "actual_loading_date",
                "actual_unloading_date",
                "deal_buyer_debt_UPD",
                "seller_percent",
                "buyer_percent",
                "manager_percent",
                "payback_day_for_buyer",
                "delivery_date_to_buyer",
                "id_from_1c",
                "postponement_pay_for_buyer",
                "seller_name",
                "buyer_name",
                "close_deal_date",
                "cash",
            )
            .filter(Q(actual_loading_date__lt=self.start_date))
        )
        # часть до стартовой даты
        for entity_inn, pa_data_class in self.result_data.items():
            salary_before_start_date = self._calc_query_salary_amount(
                manager_complete_deals_before_startdate.filter(entity__inn=entity_inn)
            )
            if isinstance(pa_data_class, PersonalAreaData):
                pa_data_class.cur_balance += round(salary_before_start_date, 2)
                # sub salary if get_wade
                if update_wage_book := self._get_updated_entitys_wage_book(
                    end_date=self.end_date,
                    start_date=self.start_date,
                ):
                    pa_data_class.cur_balance -= round(
                        sum(
                            y["pay_quantity"]
                            for y in update_wage_book[entity_inn].values()
                        ),
                        2,
                    )

    def _get_updated_entitys_wage_book(
        self,
        end_date: datetime,
        start_date: datetime | None = None,
    ) -> dict[str, dict] | None:
        updated_entity_book = {}
        for cur_entity in self.entitys_list:
            if tmp_data := self._get_cur_salary_balance(cur_entity):
                updated_geted_wage = {
                    cur_uuid: cur_data
                    for cur_uuid, cur_data in tmp_data.history.items()
                    if cur_data["type"] == "IssuedSalary"
                    and self._get_wage_datas_find(
                        date_and_wage=DatePayQuantity(
                            cur_data["date"], cur_data["pay_quantity"]
                        ),
                        date_end=end_date,
                        date_start=start_date,
                    )
                }
                updated_entity_book[cur_entity] = updated_geted_wage
        return updated_entity_book if len(updated_entity_book.items()) else None

    def get_manager_deals(self) -> None:
        # завершенные сделки в периоде
        self.manager_complete_deals_in_period = (
            BaseDealEggsModel.objects.filter(Q(status=4))
            .filter(  # add select related
                Q(seller__manager=self.manager.pk)
                | Q(buyer__manager=self.manager.pk)
                | Q(deal_director=self.manager.pk)
            )
            .select_related(
                "seller",
                "seller__requisites",
                "buyer",
                "buyer__requisites",
                "additional_expense",
                "entity",
            )
            .filter(
                Q(actual_unloading_date__gte=self.start_date)
                & Q(actual_unloading_date__lte=self.end_date)
            )
            .annotate(
                seller_percent=Case(
                    When(seller__manager=self.manager.pk, then=F("margin") * 0.05),
                ),
                buyer_percent=Case(
                    When(buyer__manager=self.manager.pk, then=F("margin") * 0.05),
                ),
                manager_percent=Case(
                    When(deal_director=self.manager.pk, then=F("margin") * 0.045),
                ),
            )
            .annotate(
                seller_name=F("seller__requisites__name"),
                buyer_name=F("buyer__requisites__name"),
                expense_bonus=F("additional_expense__bonus"),
            )
            .annotate(
                manager_bid=ExpressionWrapper(
                    Coalesce(
                        Case(
                            When(seller__manager=self.manager.pk, then=Value(0.05)),
                            default=Value(0),
                            output_field=FloatField(),
                        ),
                        0,
                    )
                    + Coalesce(
                        Case(
                            When(buyer__manager=self.manager.pk, then=Value(0.05)),
                            default=Value(0),
                            output_field=FloatField(),
                        ),
                        0,
                    )
                    + Coalesce(
                        Case(
                            When(deal_director=self.manager.pk, then=Value(0.045)),
                            default=Value(0),
                            output_field=FloatField(),
                        ),
                        0,
                    ),
                    output_field=FloatField(),
                )
                * 100
            )
            .annotate(
                cash_bonus=Case(
                    When(
                        cash=True,
                        then=Round(
                            ExpressionWrapper(
                                F("deal_buyer_debt_UPD")
                                / 200
                                / 14.5
                                * F("manager_bid"),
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
                "manager_bid",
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
                "seller_percent",
                "buyer_percent",
                "manager_percent",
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

        # текущие сделки
        self.manager_deals_in_work = (
            BaseDealEggsModel.objects.filter(Q(status=3))
            .filter(
                Q(seller__manager=self.manager.pk)
                | Q(buyer__manager=self.manager.pk)
                | Q(deal_director=self.manager.pk)
            )
            .select_related(
                "seller",
                "seller__requisites",
                "buyer",
                "buyer__requisites",
                "additional_expense",
                "entity",
            )
            .filter(
                Q(actual_unloading_date__gte=self.start_date)
                & Q(actual_unloading_date__lte=self.end_date)
            )
            .annotate(
                seller_percent=Case(
                    When(seller__manager=self.manager.pk, then=F("margin") * 0.05),
                ),
                buyer_percent=Case(
                    When(buyer__manager=self.manager.pk, then=F("margin") * 0.05),
                ),
                manager_percent=Case(
                    When(deal_director=self.manager.pk, then=F("margin") * 0.045),
                ),
            )
            .annotate(
                seller_name=F("seller__requisites__name"),
                buyer_name=F("buyer__requisites__name"),
                expense_bonus=F("additional_expense__bonus"),
            )
            .annotate(
                manager_bid=ExpressionWrapper(
                    Coalesce(
                        Case(
                            When(seller__manager=self.manager.pk, then=Value(0.05)),
                            default=Value(0),
                            output_field=FloatField(),
                        ),
                        0,
                    )
                    + Coalesce(
                        Case(
                            When(buyer__manager=self.manager.pk, then=Value(0.05)),
                            default=Value(0),
                            output_field=FloatField(),
                        ),
                        0,
                    )
                    + Coalesce(
                        Case(
                            When(deal_director=self.manager.pk, then=Value(0.045)),
                            default=Value(0),
                            output_field=FloatField(),
                        ),
                        0,
                    ),
                    output_field=FloatField(),
                )
                * 100
            )
            .annotate(
                cash_bonus=Case(
                    When(
                        cash=True,
                        then=Round(
                            ExpressionWrapper(
                                F("deal_buyer_debt_UPD")
                                / 200
                                / 14.5
                                * F("manager_bid"),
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
                "seller",
                "buyer",
                "entity",
                "seller__manager",
                "buyer__manager",
                "deal_director",
                "is_active",
                "status",
                "margin",
                "cash_bonus",
                "manager_bid",
                "actual_loading_date",
                "actual_unloading_date",
                "deal_buyer_debt_UPD",
                "seller_percent",
                "buyer_percent",
                "manager_percent",
                "payback_day_for_buyer",
                "close_deal_date",
                "cash",
                "id_from_1c",
                "postponement_pay_for_buyer",
                "delivery_date_to_buyer",
                "seller_name",
                "buyer_name",
                "expense_bonus",
            )
        )
        for entity_inn, pa_data_class in self.result_data.items():
            # часть между стартовой датой и конечной (вкл) в завершенных сделках
            salary_complete_in_period = self._calc_query_salary_amount(
                self.manager_complete_deals_in_period.filter(entity__inn=entity_inn)
            )
            pa_data_class.period_comp_deals_balance = round(
                salary_complete_in_period, 2
            )

            # часть между стартовой датой и конечной (вкл) в незавершенных сделках
            salary_in_work_after_startdate = self._calc_query_salary_amount(
                self.manager_deals_in_work.filter(entity__inn=entity_inn)
            )
            pa_data_class.period_in_work_deals_balance = round(
                salary_in_work_after_startdate, 2
            )

    def _calc_query_salary_amount(
        self,
        query: QuerySet,
    ) -> float:
        """
        1. result form, tuple or dict?
        2. IssuedSalary ? (entity?)
        3. how sum floats in result?
        4. return json
        """
        result: float = 0
        # for cur_deal in query:
        #     if cur_deal["seller__manager"] == self.manager.pk:
        #         result += round((cur_deal["margin"] / 100 * 5), 2)
        #     if cur_deal["buyer__manager"] == self.manager.pk:
        #         result += round((cur_deal["margin"] / 100 * 5), 2)
        #     if cur_deal["deal_director"] == self.manager.pk:
        #         result += round((cur_deal["margin"] / 100 * 4.5), 2)

        for cur_deal in query:
            manager_bid = 0
            if cur_deal["seller__manager"] == self.manager.pk:
                manager_bid += 5
            if cur_deal["buyer__manager"] == self.manager.pk:
                manager_bid += 5
            if cur_deal["deal_director"] == self.manager.pk:
                manager_bid += 4.5
            if manager_bid:
                result += round((cur_deal["margin"] / 100 * manager_bid), 2)
                if cur_deal["cash"]:
                    cash_pay_quantity = round(
                        cur_deal["deal_buyer_debt_UPD"] / 200 / 14.5 * manager_bid,
                        2,
                    )
                    result += cash_pay_quantity
        return result

    def _try_to_get_month_hash(self) -> list[HashJsonBook]:
        result: list = []
        year_month: str = str(self.start_date.year) + "-" + str(self.start_date.month)
        if self.manager_balances:
            for cur_balance in self.manager_balances:
                try:
                    tmp_wage_balance = cur_balance.month_hash_dict[year_month]
                    tmp_date = datetime.strptime(year_month + "-01", "%Y-%m-%d")
                    result.append(
                        HashJsonBook(tmp_wage_balance, tmp_date, cur_balance.entity)
                    )
                except (KeyError, AttributeError):
                    pass
        return result

    @staticmethod
    def _get_wage_datas_find(
        date_and_wage: DatePayQuantity,
        date_end: datetime,
        date_start: datetime | None = None,
    ) -> float | None:
        convert_date = datetime.strptime(date_and_wage.date, "%Y-%m-%d").date()
        # if date_start:
        #     if convert_date >= date_start and convert_date <= date_end:
        #         return date_and_wage.pay_quantity
        #     else:
        #         return None
        # else:
        if convert_date <= date_end:
            return date_and_wage.pay_quantity
        else:
            return None

    def _construct_result_data(self) -> None:
        for entity_inn, pa_data_class in self.result_data.items():
            if update_wage_book := self._get_updated_entitys_wage_book(
                end_date=self.end_date,
                start_date=self.start_date,
            ):
                if isinstance(pa_data_class, PersonalAreaData):
                    pa_data_class.update_wage_book = update_wage_book.get(
                        entity_inn, None
                    )

    def _convert_dataclass_to_dict(self) -> None:
        for entity_inn, pa_data_class in self.result_data.items():
            if isinstance(pa_data_class, PersonalAreaData):
                self.result_data[entity_inn] = asdict(pa_data_class)
        self.result_data.update(
            {"manager_complete_deals_in_period": self.manager_complete_deals_in_period}
        )
        self.result_data.update({"manager_deals_in_work": self.manager_deals_in_work})

    @transaction.atomic
    def main(self) -> dict:
        self._check_manager_role()
        self.get_all_manager_balances()
        self.get_cur_balance_for_date()
        self.get_manager_deals()
        self._construct_result_data()
        self._convert_dataclass_to_dict()
        return self.result_data


class IssuanceSalary:
    """
    Забрал
    """

    def __init__(self, serializer_data: OrderedDict, owner: CustomUser):
        self.owner = owner
        self.serializer_data = serializer_data
        self.convert_data: IssuedSalaryJson | None = None
        self.manager_balance: PersonalSalaryBalanceEggs | None = None

    def convert_serializer_data(self):
        try:
            self.serializer_data["owner_id"] = self.owner.pk
            self.convert_data = IssuedSalaryJson(**self.serializer_data)
        except Exception as e:
            raise custom_error(f"some wrong in convert data {e}", 433)

    def get_manager_balance(self):
        if self.convert_data:
            self.manager_balance = (
                CustomUser.objects.get(pk=self.convert_data.manager_id)
                .manager_pa.filter(entity=self.convert_data.entity)
                .first()
            )

    @transaction.atomic
    def update_manager_balance_json(self):
        if self.manager_balance and self.convert_data:
            self.manager_balance.cur_balance -= round(
                self.convert_data["pay_quantity"], 2
            )
            # salary_update.delay(self.convert_data)  # TODO delay and transaction not friendly
            salary_update(self.convert_data)

    def main(self):
        self.convert_serializer_data()
        self.get_manager_balance()
        self.update_manager_balance_json()


def get_all_manager_deals_sync(cur_manager: CustomUser) -> QuerySet:
    manager_complete_deals_in_period = (
        BaseDealEggsModel.objects.filter(Q(status=4))
        .filter(
            Q(seller__manager=cur_manager.pk)
            | Q(buyer__manager=cur_manager.pk)
            | Q(deal_director=cur_manager.pk)
        )
        .select_related(
            "seller",
            "buyer",
            "entity",
        )
        .annotate(
            seller_percent=Case(
                When(seller__manager=cur_manager.pk, then=F("margin") * 0.05),
            ),
            buyer_percent=Case(
                When(buyer__manager=cur_manager.pk, then=F("margin") * 0.05),
            ),
            manager_percent=Case(
                When(deal_director=cur_manager.pk, then=F("margin") * 0.045),
            ),
        )
        .annotate(
            manager_bid=ExpressionWrapper(
                Coalesce(
                    Case(
                        When(seller__manager=cur_manager.pk, then=Value(0.05)),
                        default=Value(0),
                        output_field=FloatField(),
                    ),
                    0,
                )
                + Coalesce(
                    Case(
                        When(buyer__manager=cur_manager.pk, then=Value(0.05)),
                        default=Value(0),
                        output_field=FloatField(),
                    ),
                    0,
                )
                + Coalesce(
                    Case(
                        When(deal_director=cur_manager.pk, then=Value(0.045)),
                        default=Value(0),
                        output_field=FloatField(),
                    ),
                    0,
                ),
                output_field=FloatField(),
            )
            * 100
        )
        .annotate(
            cash_bonus=Case(
                When(
                    cash=True,
                    then=Round(
                        ExpressionWrapper(
                            F("deal_buyer_debt_UPD") / 200 / 14.5 * F("manager_bid"),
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
            "manager_bid",
            "seller",
            "buyer",
            "entity",
            "seller__manager",
            "buyer__manager",
            "deal_director",
            "is_active",
            "status",
            "margin",
            "actual_loading_date",
            "actual_unloading_date",
            "deal_buyer_debt_UPD",
            "seller_percent",
            "buyer_percent",
            "manager_percent",
            "id_from_1c",
            "close_deal_date",
            "cash",
        )
    )
    return manager_complete_deals_in_period


def get_current_personal_manager_balance(
    manager: CustomUser,
) -> dict[str, list | float]:
    sum_entity_balances: float = 0
    combine_entity_history: list = []
    manager_balances = manager.manager_pa.all()
    for balance in manager_balances:
        if history := list(balance.history.values()):
            combine_entity_history += history  # TODO REF THIS algoritm On to large!
            sum_entity_balances += balance.cur_balance
    result_history = sorted(
        sorted(
            combine_entity_history,
            key=lambda x: x["edit_dt"],
            reverse=True,
        ),
        key=lambda x: x["date"],
        reverse=True,
    )
    response: dict[str, list | float] = {
        "current_balance": sum_entity_balances,
        "history": result_history,
    }
    return response
