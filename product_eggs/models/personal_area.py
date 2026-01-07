from django.db import models, transaction

from general_layout.balance.models.personal_area import PersonalSalaryBalance
from product_eggs.models.entity import EntityEggs
from product_eggs.services.validationerror import custom_error
from users.models import CustomUser


class PersonalSalaryBalanceEggs(PersonalSalaryBalance):

    class Meta:
        db_table = 'PersonalSalaryBalanceEggs'
        verbose_name = 'Личный баланс'
        verbose_name_plural = 'Личные балансы'
        ordering = ['pk']

    current_manager = models.ForeignKey(
        CustomUser,
        related_name='manager_pa',
        verbose_name='Менеджер',
        on_delete=models.PROTECT,
        null=True,
    )
    entity = models.ForeignKey(
        EntityEggs, related_name='entity_pa',
        verbose_name='Юр. лицо',
        on_delete=models.PROTECT,
        null=True,
    )

    def check_lock_relations(self):
        if self.current_manager != self.__current_manager:
            raise custom_error(
                f'PersonalSalaryBalanceEggs wrong (cant change manager)', 433
            )
        if self.entity != self.__entity:
            raise custom_error(
                f'PersonalSalaryBalanceEggs wrong (cant change entity)', 433
            )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.__current_manager = self.current_manager
        self.__entity = self.entity

    def save(self, *args, **kwargs):
        creating = not bool(self.pk)
        if creating:
            res = super().save(*args, **kwargs)
            return res

        self.check_lock_relations()
        return super().save(*args, **kwargs)

    def __str__(self):
        if self.entity and self.current_manager:
            return f'Баланс менеджера {self.current_manager.username}, {self.entity.name}.'
        return f'Персональный баланс №{self.pk}'

    # @transaction.atomic
    # def _sync(self):
    #     from product_eggs.services.data_class.data_class import AccrualSalaryJson
    #     from product_eggs.services.personal_area import get_all_manager_deals_sync
    #     from product_eggs.tasks.personal_balance_hash_saver import update_manager_salary_balance
    #     manager_deals = get_all_manager_deals_sync(self.current_manager).filter(entity=self.entity)
    #     seller = round(sum(list(map(lambda x: x['seller_percent'] if x['seller_percent'] else 0, manager_deals))), 2)
    #     buyer = round(sum(list(map(lambda x: x['buyer_percent'] if x['buyer_percent'] else 0, manager_deals))), 2)
    #     manager = round(sum(list(map(lambda x: x['manager_percent'] if x['manager_percent'] else 0, manager_deals))), 2)
    #     result = sum(filter(None, [seller, buyer, manager]))
    #     #need sub issued_salary
    #     difference = self.cur_balance - result
    #     if difference:
    #         #save old history
    #         self.arch_sync.update(self.history)
    #         issued_salary = {}
    #         #collect issued data
    #         [issued_salary.update({k: v}) for k, v in self.history.items() if v['type'] == 'IssuedSalary']
    #         #clear history
    #         self.history.clear()
    #         self.save()
    #         #reupdate history
    #         for cur_deal in manager_deals:
    #             #calc total bid
    #             bid = 0
    #             bid = sum(filter(None, [cur_deal['seller_percent'], cur_deal['buyer_percent'], cur_deal['manager_percent']]))
    #             # if cur_deal.seller_percent:  #TODO ref 'if'
    #             #     bid += 5
    #             # if cur_deal.buyer_percent:
    #             #     bid += 5
    #             # if cur_deal.manager_percent:
    #             #     bid += 4.5
    #             #recreate json accural for resave
    #             salary = AccrualSalaryJson(
    #                 date=cur_deal['close_deal_date'],
    #                 entity=cur_deal['entity'],
    #                 pay_quantity=round(cur_deal['margin']*bid, 2),
    #                 deal_id=cur_deal['id'],
    #                 id_from_1c=cur_deal['id_from_1c'],
    #                 bid=bid,
    #             )
    #             update_manager_salary_balance(self.current_manager, salary)
    #         #reupdate new hisrory issued salary
    #         self.history.update(issued_salary)
