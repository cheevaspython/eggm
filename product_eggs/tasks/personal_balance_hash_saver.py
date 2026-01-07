from collections import namedtuple
from celery import shared_task
from celery.utils.log import get_task_logger

from django.db import transaction

from config.settings import ENTITY_BOOK
from product_eggs.models.base_deal import BaseDealEggsModel
from product_eggs.models.entity import EntityEggs
from product_eggs.models.personal_area import PersonalSalaryBalanceEggs
from product_eggs.permissions.validate_user import managers
from product_eggs.services.create_model import CreatorNewModel
from product_eggs.services.data_class.data_class import (
    AccrualSalaryJson, IssuedSalaryJson
)
from product_eggs.services.documents.documents_get import SalaryJsonSaver
from product_eggs.services.validationerror import custom_error
from users.models import CustomUser

logger = get_task_logger(__name__)

manager_salary_percent = 0.05
director_salary_percent = 0.045
manager_roles: tuple = ("1", "2", "3", "5")
ManagerAndBid = namedtuple('manager_bid', ['manager', 'bid'])
ManagerJson = namedtuple('manager_json', ['manager', 'json'])


@shared_task
def compare_pa_balances_and_sync() -> None:
    from product_eggs.services.personal_area_sync import sync_manager_pa
    for cur_manager in managers():
        update_manager = personal_balance_manager_check_and_create(cur_manager)
        for cur_balance in update_manager.manager_pa.all():
            sync_manager_pa(cur_manager, cur_balance)


@shared_task
def salary_update(
        json_or_deal_id: IssuedSalaryJson | int) -> None:
    if isinstance(json_or_deal_id, IssuedSalaryJson):
        update_manager_salary_balance_for_salary_balance(json_or_deal_id)
    elif isinstance(json_or_deal_id, int):
        cur_deal = BaseDealEggsModel.objects.get(pk=json_or_deal_id)
        deal_service = SalaryUpdateForCompDeal(cur_deal)
        deal_service.calc_update_main()
    else:
        raise custom_error('error in entry data in salary_update', 433)


def update_manager_salary_balance(
        manager: CustomUser,
        salary_data: IssuedSalaryJson | AccrualSalaryJson):
    with transaction.atomic():
        balance = personal_balance_manager_check_and_create(
            manager
        ).manager_pa.filter(entity=salary_data.entity).first()
        calc_save_manager_salary_balance(balance, salary_data)


def update_manager_salary_balance_for_salary_balance(save_data: IssuedSalaryJson):
    update_manager_salary_balance(
        # TODO AttributeError: 'int' object has no attribute 'manager_id' !!!!
        CustomUser.objects.get(pk=save_data.manager_id),
        save_data,
    )


class SalaryUpdateForCompDeal():
    """
    calc and wright managers salary and bonus, for comp deal.
    """

    def __init__(self, cur_deal: BaseDealEggsModel):
        self.cur_deal = cur_deal
        self.managers: list[ManagerAndBid] = [
            ManagerAndBid(self.cur_deal.seller.manager,
                          manager_salary_percent),
            ManagerAndBid(self.cur_deal.buyer.manager, manager_salary_percent),
            ManagerAndBid(self.cur_deal.deal_director,
                          director_salary_percent)
        ]
        if self.cur_deal.extra_manager_sell:
            self.managers[0] = ManagerAndBid(
                self.cur_deal.extra_manager_sell, manager_salary_percent
            )
        if self.cur_deal.extra_manager_buy:
            self.managers[1] = ManagerAndBid(
                self.cur_deal.extra_manager_buy, manager_salary_percent
            )

    def _calc_deal_salary(self, cash: bool = False) -> None:
        salary_book: dict[int, ManagerJson] = {}
        for man_bid in self.managers:
            if self.cur_deal.margin or self.cur_deal.margin == 0:  # TODO need to test logic elif
                salary = AccrualSalaryJson(
                    date=self.cur_deal.close_deal_date.strftime("%Y-%m-%d"),
                    entity=self.cur_deal.entity.inn,
                    pay_quantity=self._calc_formula(
                        self.cur_deal, man_bid, cash),
                    deal_id=self.cur_deal.pk,
                    id_from_1c=self.cur_deal.id_from_1c,
                    bid=round(man_bid.bid, 3),
                    cash_sold=cash,
                )
                try:
                    if man_bid.manager.pk in salary_book.keys():
                        update_json = self._update_accuralsalary_json(
                            salary_book[man_bid.manager.pk][1], salary, cash)
                        salary_book.pop(man_bid.manager.pk)
                        salary_book.update(
                            {man_bid.manager.pk: ManagerJson(man_bid.manager, update_json)})
                    else:
                        salary_book.update(
                            {man_bid.manager.pk: ManagerJson(man_bid.manager, salary)})
                except AttributeError as e:
                    raise custom_error(
                        f'error in deal_manager field (mb) {e}', 433)
            else:
                raise custom_error(
                    f'margin error in deal {self.cur_deal.pk}', 433)
        for _, json in salary_book.items():
            update_manager_salary_balance(json.manager, json.json)

    @staticmethod
    def _calc_formula(cur_deal: BaseDealEggsModel,
                      man_bid: ManagerAndBid,
                      cash: bool = False
                      ) -> float:
        if cash:
            # mb managers_cash  TODO
            return round(cur_deal.deal_buyer_debt_UPD/200/14.5*(man_bid.bid*100), 2)
        else:
            return round(cur_deal.margin*man_bid.bid, 2)

    def _update_accuralsalary_json(self,
                                   first: AccrualSalaryJson,
                                   second: AccrualSalaryJson,
                                   cash: bool,
                                   ) -> AccrualSalaryJson:
        updated_salary_json = AccrualSalaryJson(
            date=first.date,
            entity=first.entity,
            pay_quantity=round(first.pay_quantity + second.pay_quantity, 2),
            deal_id=first.deal_id,
            id_from_1c=first.id_from_1c,
            bid=first.bid + second.bid,
            cash_sold=cash,
        )
        return updated_salary_json

    def _calc_stok_deal(self):
        salary_bonus = AccrualSalaryJson(
            date=self.cur_deal.close_deal_date.strftime("%Y-%m-%d"),
            entity=self.cur_deal.entity.inn,
            pay_quantity=self.cur_deal.additional_expense.bonus,
            deal_id=self.cur_deal.pk,
            id_from_1c=self.cur_deal.id_from_1c,
            bid=0,
            cash_sold=self.cur_deal.cash,
            bonus=self.cur_deal.stock_deal,
        )
        # TODO mb not manager, mb owner?
        update_manager_salary_balance(
            self.cur_deal.seller.manager, salary_bonus)

    @transaction.atomic
    def calc_update_main(self):
        if self.cur_deal.stock_deal:
            self._calc_stok_deal()
            return
        if self.cur_deal.margin:
            self._calc_deal_salary()
        if self.cur_deal.cash:
            self._calc_deal_salary(cash=True)


def calc_save_manager_salary_balance(
    manager_salary_balance: PersonalSalaryBalanceEggs,
    salary_data: AccrualSalaryJson | IssuedSalaryJson,
) -> None:
    if isinstance(salary_data, AccrualSalaryJson):
        manager_salary_balance.cur_balance += salary_data.pay_quantity
    elif isinstance(salary_data, IssuedSalaryJson):
        manager_salary_balance.cur_balance -= salary_data.pay_quantity
    else:
        raise custom_error(
            'calc_save_manager_salary_balance error type save_data', 433)
    salary_saver = SalaryJsonSaver(salary_data, manager_salary_balance)
    salary_saver.data_number_json_saver()


def personal_balance_manager_check_and_create(manager: CustomUser) -> CustomUser:
    if manager.role in manager_roles:
        all_balances = manager.manager_pa.all()
        if len(all_balances) == len(ENTITY_BOOK.items()):
            return manager
        else:
            for inn in ENTITY_BOOK.values():
                manager_balance = all_balances.filter(entity=inn)
                if len(manager_balance) == 0:
                    new_obj = CreatorNewModel(
                        ('PersonalSalaryBalanceEggs',),
                        entity=EntityEggs.objects.get(pk=inn),
                        current_manager=manager
                    )
                    new_obj.create()
                elif len(manager_balance) == 1:
                    pass
                else:
                    raise custom_error(
                        'error in quantity balances in check/create person balance', 433)
            return manager
    else:
        raise custom_error(
            'wrong role manager to check/create person balance', 433)


# @shared_task
# def personal_cur_balance_saver_to_hash() -> None:
#     cur_date = datetime.today()
#     for cur_manager in managers():
#         cur_balance_hash_saver(personal_balance_manager_check_and_create(cur_manager), cur_date)
#     logger.info('run personal_cur_balance_saver_to_hash task')
#
#
# def cur_balance_hash_saver(manager: CustomUser, today: datetime) -> None:
#     all_balances: QuerySet[PersonalSalaryBalanceEggs] = manager.manager_pa.all()
#     str_date = str(today.year) + '-' + str(today.month)
#     for balance in all_balances:
#         balance.month_hash_dict[str_date] = ...  # long orm in first step, or pre hash + month balance
#         balance.save()
