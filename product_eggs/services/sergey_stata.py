from datetime import datetime, timedelta, timezone
from django.db.models import Q, FloatField, QuerySet, Sum, F, Value

from product_eggs.models.base_deal import BaseDealEggsModel
from product_eggs.models.documents import DocumentsDealEggsModel
from product_eggs.serializers.applications_serializers import (
    ApplicationSellerEggsSerializerStat,
)
from product_eggs.serializers.base_deal_serializers import BaseDealEggsSerializerStat
from product_eggs.services.validationerror import custom_error


class SergeyStatistic:
    """
    -------------------------------------------------------------------
    # 5.
    # TODO chto delat s pereplatoy????    deal_buyer_pay_amount > 0 ???
    deals_query = BaseDealEggsModel.objects.filter(
        Q(status__gte=3) &
        Q(deal_buyer_pay_amount__gt=0)
    )
    -------------------------------------------------------------------
    >
        payback_day_for_us,
        payback_day_for_buyer,
    >
        deal_our_pay_amount,
        deal_buyer_pay_amount,
    >
    TODO separate for entity!

    0. in deal -> close_deal_date == payed
    1. prepay (appseller, deferred_payment (pay_quantity)) (mb calc on python)
    2. in product (deal_status 6 - 9)
    3. postpay (deal_status > 9, date < deal_buyer_pay_amount or > na 1 day))
    4. prosrochka (date > deal_buyer_pay_amount , bolshe chem 1 day)
    """

    piligrim_inn = "5612163931"
    mercury_inn = "5048057438"

    def __init__(self) -> None:
        self.entity_book: dict[str, dict] = {
            self.piligrim_inn: dict(
                prepay=dict(
                    total_amount=0,
                    total_app_amount=0,
                    total_query=None,
                    total_app_query=list(),
                ),
                in_product=dict(
                    total_amount=0,
                    total_query=None,
                ),
                post_pay=dict(
                    total_amount=0,
                    total_query=None,
                ),
                delay_pay=dict(
                    total_amount=0,
                    total_query=None,
                ),
            ),
            self.mercury_inn: dict(
                prepay=dict(
                    total_amount=0,
                    total_app_amount=0,
                    total_query=None,
                    total_app_query=list(),
                ),
                in_product=dict(
                    total_amount=0,
                    total_query=None,
                ),
                post_pay=dict(
                    total_amount=0,
                    total_query=None,
                ),
                delay_pay=dict(
                    total_amount=0,
                    total_query=None,
                ),
            ),
        }

    def _get_prepay(self) -> None:
        deals_query: QuerySet[BaseDealEggsModel]

        # construct prepay apps
        app_docs = DocumentsDealEggsModel.objects.filter(
            ~Q(dealmodel_app_seller=None) & Q(dealmodel=None)
        )
        for doc_model in app_docs:
            if (
                doc_model.data_number_json
                and doc_model.data_number_json["doc_type"] == "payment_order_incoming"
            ):
                match doc_model.data_number_json["entity"]:
                    case self.piligrim_inn:
                        self.entity_book[self.piligrim_inn]["prepay"][
                            "total_app_amount"
                        ] += doc_model.data_number_json["pay_quantity"]
                        serializer = ApplicationSellerEggsSerializerStat(
                            doc_model.dealmodel_app_seller.select_related(
                                "current_seller", "current_seller__requisites"
                            )
                            .annotate(
                                grisha_loh=Value(
                                    doc_model.data_number_json["pay_quantity"],
                                    output_field=FloatField(),
                                )
                            )
                            .first()
                        )
                        if serializer.data:
                            self.entity_book[self.piligrim_inn]["prepay"][
                                "total_app_query"
                            ].append(serializer.data)
                    case self.mercury_inn:
                        self.entity_book[self.mercury_inn]["prepay"][
                            "total_app_amount"
                        ] += doc_model.data_number_json["pay_quantity"]
                        serializer = ApplicationSellerEggsSerializerStat(
                            doc_model.dealmodel_app_seller.all()
                            .select_related(
                                "current_seller", "current_seller__requisites"
                            )
                            .annotate(
                                grisha_loh=Value(
                                    doc_model.data_number_json["pay_quantity"],
                                    output_field=FloatField(),
                                )
                            )
                            .first()
                        )
                        if serializer.data:
                            self.entity_book[self.piligrim_inn]["prepay"][
                                "total_app_query"
                            ].append(serializer.data)
                    case _:
                        raise custom_error(
                            "Error in inn entity in SergeyStatistic", 433
                        )

        deals_query = BaseDealEggsModel.objects.select_related(
            "seller", "buyer", "buyer__requisites", "seller__requisites"
        ).filter(Q(deal_status__lt=6) & Q(deal_our_pay_amount__gt=0))
        for entity_inn in self.entity_book.keys():
            serializer = BaseDealEggsSerializerStat(
                deals_query.filter(entity=entity_inn).annotate(
                    grisha_loh=F("deal_our_pay_amount")
                ),
                many=True,
            )
            self.entity_book[entity_inn]["prepay"]["total_query"] = serializer.data

            if cur_amount := deals_query.filter(entity=entity_inn).aggregate(
                Sum("deal_our_pay_amount")
            )["deal_our_pay_amount__sum"]:
                self.entity_book[entity_inn]["prepay"]["total_amount"] = cur_amount

    def _get_in_product(self) -> None:
        deals_query: QuerySet[BaseDealEggsModel]
        deals_query = BaseDealEggsModel.objects.select_related(
            "seller", "buyer", "buyer__requisites", "seller__requisites"
        ).filter(
            Q(deal_status__gte=6) & Q(deal_status__lt=9) & Q(deal_our_pay_amount__gt=0)
        )
        for entity_inn in self.entity_book.keys():
            serializer = BaseDealEggsSerializerStat(
                deals_query.filter(Q(entity=entity_inn)).annotate(
                    grisha_loh=F("deal_our_pay_amount")
                ),
                many=True,
            )
            self.entity_book[entity_inn]["in_product"]["total_query"] = serializer.data

            if cur_amount := deals_query.filter(entity=entity_inn).aggregate(
                Sum("deal_our_pay_amount")
            )["deal_our_pay_amount__sum"]:
                self.entity_book[entity_inn]["in_product"]["total_amount"] = cur_amount

    def _get_postpay(self) -> None:
        deals_query: QuerySet[BaseDealEggsModel]
        deals_query = BaseDealEggsModel.objects.select_related(
            "seller", "buyer", "buyer__requisites", "seller__requisites"
        ).filter(
            Q(deal_buyer_pay_amount__lt=0)
            & Q(deal_status__gt=9)
            & Q(
                payback_day_for_buyer__gte=datetime.now(timezone.utc)
                + timedelta(days=1)
            )
        )
        for entity_inn in self.entity_book.keys():
            serializer = BaseDealEggsSerializerStat(
                deals_query.filter(entity=entity_inn).annotate(
                    grisha_loh=F("deal_buyer_pay_amount")
                ),
                many=True,
            )
            self.entity_book[entity_inn]["post_pay"]["total_query"] = serializer.data

            self.entity_book[entity_inn]["post_pay"]["total_amount"]
            if cur_amount := deals_query.filter(Q(entity=entity_inn)).aggregate(
                Sum("deal_buyer_pay_amount")
            )["deal_buyer_pay_amount__sum"]:
                if cur_amount <= 0:
                    self.entity_book[entity_inn]["post_pay"]["total_amount"] = abs(
                        cur_amount
                    )
                else:
                    raise custom_error("pospay amount error", 433)

    def _get_delay_pay(self) -> None:
        deals_query: QuerySet[BaseDealEggsModel]
        deals_query = BaseDealEggsModel.objects.select_related(
            "seller",
            "buyer",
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
        for entity_inn in self.entity_book.keys():
            serializer = BaseDealEggsSerializerStat(
                deals_query.filter(entity=entity_inn).annotate(
                    grisha_loh=F("deal_buyer_pay_amount")
                ),
                many=True,
            )
            self.entity_book[entity_inn]["delay_pay"]["total_query"] = serializer.data

            if cur_amount := deals_query.filter(entity=entity_inn).aggregate(
                Sum("deal_buyer_pay_amount")
            )["deal_buyer_pay_amount__sum"]:
                if cur_amount <= 0:
                    self.entity_book[entity_inn]["delay_pay"]["total_amount"] = abs(
                        cur_amount
                    )
                else:
                    raise custom_error("pospay amount error", 433)

    def calc_statictic(self) -> dict[str, dict]:
        self._get_prepay()
        self._get_in_product()
        self._get_postpay()
        self._get_delay_pay()

        return self.entity_book
