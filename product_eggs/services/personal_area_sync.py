from django.db import transaction
from django.db.models import QuerySet

from product_eggs.models.personal_area import PersonalSalaryBalanceEggs
from product_eggs.services.data_class.data_class import AccrualSalaryJson
from product_eggs.services.personal_area import get_all_manager_deals_sync
from product_eggs.tasks.personal_balance_hash_saver import update_manager_salary_balance
from users.models import CustomUser


@transaction.atomic
def sync_manager_pa(
    current_manager: CustomUser,
    personal_balance: PersonalSalaryBalanceEggs,
) -> None:
    """
    compare comp deals and cur_bal in models pa,
    if different -> sync and rebuild pa history
    """
    if man_deals := separate_history_and_reset_balance(
        current_manager, personal_balance
    ):
        recreate_pa_history(man_deals, current_manager)
        updated_balance = PersonalSalaryBalanceEggs.objects.get(pk=personal_balance.pk)
        calc_cur_balance_for_history(updated_balance)


@transaction.atomic
def separate_history_and_reset_balance(
    current_manager: CustomUser,
    personal_balance: PersonalSalaryBalanceEggs,
) -> QuerySet | None:
    manager_deals = get_all_manager_deals_sync(current_manager).filter(
        entity=personal_balance.entity
    )
    seller = round(
        sum(
            list(
                map(
                    lambda x: x["seller_percent"] if x["seller_percent"] else 0,
                    manager_deals,
                )
            )
        ),
        2,
    )
    buyer = round(
        sum(
            list(
                map(
                    lambda x: x["buyer_percent"] if x["buyer_percent"] else 0,
                    manager_deals,
                )
            )
        ),
        2,
    )
    manager = round(
        sum(
            list(
                map(
                    lambda x: x["manager_percent"] if x["manager_percent"] else 0,
                    manager_deals,
                )
            )
        ),
        2,
    )
    result = sum(filter(None, [seller, buyer, manager]))
    issued_salary = {}
    # collect issued data
    [
        issued_salary.update({k: v})
        for k, v in personal_balance.history.items()
        if v["type"] == "IssuedSalary"
    ]
    issued_quantity: float = sum(
        map(lambda x: x["pay_quantity"], issued_salary.values())
    )
    difference = personal_balance.cur_balance - (result + issued_quantity)
    if difference:
        # save old history
        personal_balance.arch_sync.update(personal_balance.history)
        # clear history
        personal_balance.history.clear()
        # reupdate new hisrory issued salary
        personal_balance.history.update(issued_salary)
        personal_balance.save()
        return manager_deals


def recreate_pa_history(
    manager_deals: QuerySet,
    manager: CustomUser,
) -> None:
    for cur_deal in manager_deals:
        manager_bid = 0
        if cur_deal["seller_percent"]:
            manager_bid += 0.05
        if cur_deal["buyer_percent"]:
            manager_bid += 0.05
        if cur_deal["manager_percent"]:
            manager_bid += 0.045
        if manager_bid:
            salary = AccrualSalaryJson(
                date=str(cur_deal["close_deal_date"]),
                entity=cur_deal["entity"],
                pay_quantity=round(cur_deal["margin"] * manager_bid, 2),
                deal_id=cur_deal["id"],
                id_from_1c=cur_deal["id_from_1c"],
                bid=manager_bid,
            )
            if cur_deal["cash"]:
                cash_pay_quantity = round(
                    cur_deal["deal_buyer_debt_UPD"] / 200 / 14.5 * (manager_bid * 100),
                    2,
                )
                salary.pay_quantity += cash_pay_quantity
                salary.cash_sold = True
            update_manager_salary_balance(manager, salary)


def calc_cur_balance_for_history(
    pa_balance: PersonalSalaryBalanceEggs,
) -> None:
    issued_quantity: float = sum(
        map(
            lambda x: x["pay_quantity"] if x["type"] == "IssuedSalary" else 0,
            pa_balance.history.values(),
        )
    )
    accural_quantity: float = sum(
        map(
            lambda x: x["pay_quantity"] if x["type"] == "AccrualSalary" else 0,
            pa_balance.history.values(),
        )
    )
    pa_balance.cur_balance = round(accural_quantity - issued_quantity, 2)
    pa_balance.save()
