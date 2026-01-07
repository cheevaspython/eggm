import logging
from celery import shared_task

from django.db.models import Model

from product_eggs.models.balance import BalanceBaseClientEggs
from product_eggs.services.base_deal.margin import (
    calculate_margin,
    calculate_margin_import,
)
from users.models import CustomUser

logger = logging.getLogger(__name__)


@shared_task
def change_client_balance(cur_balance_model_id: int, delta: float, cash: bool) -> None:
    """
    Task changed Client balance, then change
    deal balance.
    """
    cur_balance_model = BalanceBaseClientEggs.objects.get(pk=cur_balance_model_id)
    if cash:
        cur_balance_model.balance_form_two += delta
        cur_balance_model.save()
    else:
        cur_balance_model.balance_form_one += delta
        cur_balance_model.save()


# @shared_task
def task_calc_margin(cur_model: Model, no_delivery: bool = False) -> float | None:
    from product_eggs.models.base_deal import BaseDealEggsModel
    from product_eggs.services.data_class.data_class import BaseMessageForm
    from product_eggs.services.messages.create_messages import MessagesCreator

    if isinstance(cur_model, BaseDealEggsModel):
        old_margin = cur_model.margin
        if cur_model.import_application:
            updated_margin = calculate_margin_import(cur_model)
        else:
            updated_margin = calculate_margin(
                instance=cur_model,
                no_delivery=no_delivery,
            )
        if old_margin == 0 and cur_model.status == 1:
            return updated_margin
        if updated_margin != old_margin and old_margin and cur_model.deal_status >= 3:
            try:
                editor = list(cur_model.log_status_edit_query.values())[-1]["edited_by"]
                delta = old_margin - updated_margin
                message = (
                    f"Обратите внимание, в сделке №{cur_model.pk} изменилось"
                    + f" значение маржи на {round(delta, 2)}р., после изменений пользователем: {editor}"
                )
                user = CustomUser.objects.filter(role=5)
                mess_data = BaseMessageForm(
                    message,
                    cur_model,
                    user,
                    info=True,
                )
                message_srv = MessagesCreator(mess_data)
                message_srv.create_message()

            except Exception as e:
                logger.debug("error in margin-message to napr", e)
                return updated_margin

        return updated_margin
