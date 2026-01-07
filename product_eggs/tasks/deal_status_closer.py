from datetime import datetime
from celery import shared_task

from product_eggs.models.base_deal import BaseDealEggsModel
from users.models import CustomUser


@shared_task
def check_and_close_deal(instance_id: int,
                         user_id: int,
                         close_doc_date: str | None = None) -> None:
    from product_eggs.services.base_deal.deal_status_change import DealStatusChanger
    """
    close deal if buyer all pay
    """
    instance = BaseDealEggsModel.objects.get(pk=instance_id)
    user = CustomUser.objects.get(pk=user_id)
    if close_doc_date:
        if check_buyer_close_payments(instance, close_doc_date):
            instance.deal_status_ready_to_change = True
            deal = DealStatusChanger(instance, user, close=close_doc_date)
            deal.status_changer_main()
    else:
        if instance.close_deal_date and instance.deal_status == 10:
            instance.deal_status_ready_to_change = True
            deal = DealStatusChanger(instance, user, 'close')
            deal.status_changer_main()


def check_buyer_close_payments(cur_deal: BaseDealEggsModel,
                               close_date: str) -> bool:
    """
    check for UPD + check payments
    if UPD == all payments (deal_buyer_pay_amount==0)
    return True
    else False
    """
    if cur_deal.deal_status == 10:
        if cur_deal.deal_buyer_debt_UPD:
            return True if not cur_deal.deal_buyer_pay_amount else False
    elif cur_deal.deal_status < 10 and not cur_deal.deal_buyer_pay_amount:
        if cur_deal.deal_buyer_debt_UPD:
            cur_deal.close_deal_date = datetime.strptime(
                close_date, "%d/%m/%Y")
            cur_deal.save()

    return False
