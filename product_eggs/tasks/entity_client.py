import logging
from collections import namedtuple
from celery import shared_task

from product_eggs.models.base_client import (
    BuyerCardEggs, LogicCardEggs, SellerCardEggs
)

logger = logging.getLogger(__name__)


@shared_task
def change_client_entity_list(
        cur_balance_model_id: int,
        deleter: bool = False,
) -> None:
    """
    When BalanceBaseClientEggs created or deleted
    search all client balances
    save all active entitys
    """
    from product_eggs.models.balance import BalanceBaseClientEggs
    cur_balance = BalanceBaseClientEggs.objects.filter(
        pk=cur_balance_model_id)
    if cur_balance:
        cur_balance_model = cur_balance.first()
        model_data = namedtuple(
            'model_fields', [
                'cur_client_model',
                'path_field',
            ]
        )

        if isinstance(cur_balance_model, BalanceBaseClientEggs):
            client_balance_book = {
                'buyer': model_data(BuyerCardEggs, cur_balance_model.client_buyer),
                'seller': model_data(SellerCardEggs, cur_balance_model.client_seller),
                'logic': model_data(LogicCardEggs, cur_balance_model.client_logic),
            }
            if cur_balance_model.client_buyer:
                client_type = 'buyer'
            elif cur_balance_model.client_seller:
                client_type = 'seller'
            elif cur_balance_model.client_logic:
                client_type = 'logic'
            else:
                logger.debug(
                    f'in balance model -> {cur_balance_model.pk} empty clients!')
                return

            entity = cur_balance_model.entity

            if deleter:
                if entity in client_balance_book[client_type].path_field.entitys.all():
                    client_balance_book[client_type].path_field.entitys.remove(
                        entity)

            else:
                if entity not in client_balance_book[client_type].path_field.entitys.all():
                    client_balance_book[client_type].path_field.entitys.add(
                        entity)

            client_balance_book[client_type].path_field.save()
        else:
            logger.debug(
                'wrong balance type in shared_task :'
                f' change_client_entity_list. balance = {cur_balance_model_id}')
            return
    else:
        logger.debug(
            'cant get balance : '
            f'balance = {cur_balance_model_id}')
