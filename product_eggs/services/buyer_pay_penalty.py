import logging
from datetime import datetime, timedelta, timezone

from django.db import IntegrityError
from django.db.models import Q
from django.db.models.manager import BaseManager

from product_eggs.models.base_deal import BaseDealEggsModel
from product_eggs.models.email_log import EmailLog
from product_eggs.services.data_class.data_class import BaseMessageForm
from product_eggs.services.data_class.penalty import PenaltyBuyerData
from product_eggs.services.messages.create_messages import MessagesCreator
from product_eggs.services.text.mail_body import get_mail_text
from product_eggs.tasks.smtp import send_email_from_differend_mails
from users.models import CustomUser

logger = logging.getLogger(__name__)


class BuyerPayPenaltyChecker:
    """
    1. check deal (3 base models) for penalty
    2. smtp
    2.1 send notify
    3. statistic (count sends) how calc count?


    ! need get days penalty for statistic (for max_day_penalty (5 or 10) => pretenzia
    """

    def _find_pentalty_deals(self) -> BaseManager[BaseDealEggsModel]:
        deals_query = BaseDealEggsModel.objects.select_related(
            "seller",
            "buyer",
            "documents",
            "buyer__requisites",
            "seller__requisites",
        ).filter(
            Q(deal_buyer_pay_amount__lt=0)
            & Q(deal_status__gt=9)
            & Q(
                payback_day_for_buyer__lte=datetime.now(timezone.utc)
                - timedelta(days=1)
            )
        )
        return deals_query

    def _send_penalty_notify(self, model: BaseDealEggsModel) -> None:
        message = f"Сделка: {model.pk} не оплачена в срок, нужно проконтролировать отправку письма для контрагента : {model.buyer}."
        lawyers = list(CustomUser.objects.filter(role=13))
        for user in [
            model.owner,
            model.application_from_buyer.owner,
            model.deal_manager,
        ] + lawyers:
            if isinstance(user, CustomUser):
                action = MessagesCreator(
                    BaseMessageForm(
                        message=message,
                        model=model,
                        user=user,
                    )
                )
                action.create_message()

    def _create_log(
        self,
        email_to: str | None,
        mail_body_json: dict[str, str],
        entity_name: str,
        deal: BaseDealEggsModel,
    ) -> None:
        log = EmailLog.objects.create(
            email_to=email_to,
            entity_name=entity_name,
            mail_body_json=mail_body_json,
        )
        # log.mail_body_json.update(mail_body_json)
        if documents := deal.documents:
            documents.penalty_log = log
            documents.save()
        else:
            logger.warning(f"Deal {deal.pk} havent docs!")

    def start_mailings_notify(self) -> None:
        for deal in self._find_pentalty_deals():
            if deal.documents:
                if not deal.documents.penalty_log:
                    try:
                        self._create_log(
                            email_to=deal.application_from_buyer.current_buyer.requisites.email,
                            mail_body_json=get_mail_text(
                                entity=deal.entity,
                                client_name=deal.buyer.requisites.name,
                                pay_date=deal.payback_day_for_buyer,
                                documents_deal=deal.documents,
                                documents_contragent=deal.application_from_buyer.current_buyer.documents_contract,
                                pay_amount=round(abs(deal.deal_buyer_pay_amount), 2),
                            ),
                            entity_name=deal.entity.name,
                            deal=deal,
                        )
                        self._send_penalty_notify(deal)
                    except AttributeError:
                        logger.warning(f"Deal {deal.pk} data error!")


class BuyerPayPenaltyStartSend:
    """
    2. smtp
    3. statistic (count sends) how calc count?
    """

    def __init__(
        self,
        deal: BaseDealEggsModel,
        send_data: PenaltyBuyerData,
        sender: CustomUser,
    ) -> None:
        self.deal = deal
        self.send_data = send_data
        self.sender = sender

    def send_email_task(self) -> None:
        if self.deal.entity and self.deal.documents and self.deal.documents.penalty_log:
            if self.deal.documents.penalty_log.status == "new":
                send_email_from_differend_mails.delay(
                    mail_body=self.send_data.text,
                    email_to=self.send_data.email,
                    entity_name=self.deal.entity.name,
                    log_id=self.deal.documents.penalty_log.pk,
                    sender_id=self.sender.pk,
                    sender=self.deal.entity.inn,
                )
                try:
                    self.deal.application_from_buyer.current_buyer.requisites.documents_contract.contract_preview = (
                        self.send_data.contract_data
                    )
                    self.deal.documents.buyer_penalty_preview = self.send_data.deal_data
                    self.deal.application_from_buyer.current_buyer.requisites.documents_contract.save()
                    self.deal.documents.save()
                except AttributeError:
                    logger.warning(
                        f"Cant save send_data, model error, deal: {self.deal.pk}!"
                    )
                try:
                    self.deal.application_from_buyer.current_buyer.requisites.email = (
                        self.send_data.email
                    )
                    self.deal.application_from_buyer.current_buyer.requisites.save()
                except IntegrityError:
                    logger.warning(
                        f"Cant save email, unique error, requisites: {self.deal.application_from_buyer.current_buyer.requisites.pk}!"
                    )
        else:
            logger.warning(f"Deal {self.deal.pk} havent entity!")
