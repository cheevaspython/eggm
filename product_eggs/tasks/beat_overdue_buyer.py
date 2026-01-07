from celery import shared_task
from celery.utils.log import get_task_logger

logger = get_task_logger(__name__)


@shared_task
def buyer_paydate_checker() -> None:
    """ """
    from product_eggs.services.buyer_pay_penalty import BuyerPayPenaltyChecker

    BuyerPayPenaltyChecker().start_mailings_notify()


@shared_task
def buyer_penalty_sender() -> None:
    """ """
    from product_eggs.services.penalty import mailings_penalty

    mailings_penalty()
