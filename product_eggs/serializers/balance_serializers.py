from rest_framework import serializers

from product_eggs.models.balance import BalanceBaseClientEggs
from product_eggs.models.base_client import BuyerCardEggs, LogicCardEggs, SellerCardEggs
from product_eggs.serializers.base_deal_serializers import BaseDealEggsWsSerializer
from product_eggs.serializers.documents_serializers import (
    DocumentsContractEggsSerializer,
)
from product_eggs.serializers.requisites_serializers import (
    RequisitesEggsModelSerializer,
)
from product_eggs.serializers.tails_serializers import TailsEggsSerializer
from product_eggs.services.validationerror import custom_error


class BalanceBaseClientEggsSerializer(serializers.ModelSerializer):
    current_tails = TailsEggsSerializer(read_only=True, source="tails")

    class Meta:
        model = BalanceBaseClientEggs
        fields = "__all__"


class BalanceBaseClientEggsSimpleSerializer(serializers.ModelSerializer):

    class Meta:
        model = BalanceBaseClientEggs
        fields = "__all__"


class StatisticClientSerializer(serializers.ModelSerializer):
    debt_deals = BaseDealEggsWsSerializer(
        source="basedealeggsmodel_set",
        many=True,
    )
    balance = BalanceBaseClientEggsSerializer(
        source="cur_balance",
        many=True,
    )
    current_requisites = RequisitesEggsModelSerializer(
        read_only=True,
        source="requisites",
    )
    current_contract = DocumentsContractEggsSerializer(
        read_only=True,
        source="documents_contract",
    )
    percent = serializers.SerializerMethodField()

    def get_percent(self, instance):
        result = {}
        for bal in instance.cur_balance.all():
            if bal:
                if bal.pay_limit and bal.pay_limit_cash:
                    try:
                        if bal.balance < 0:
                            percent = (
                                bal.balance / (bal.pay_limit + bal.pay_limit_cash) * 100
                            )
                        else:
                            percent = (bal.balance / 10000000) * 100
                        result[bal.entity.inn] = percent
                    except ZeroDivisionError:
                        raise custom_error(
                            f"В балансе {bal.pk}, модели {instance} лимиты равны "
                            "в сумме 0, проставьте данные для получения статистики."
                        )
                else:
                    raise custom_error(
                        f"В балансе {bal.pk}, модели {instance} не установлены лимиты, "
                        "проставьте их для получения статистики."
                    )
        return result


class StatisticBuyerClientSerializer(StatisticClientSerializer):

    class Meta:
        model = BuyerCardEggs
        fields = "__all__"


class StatisticSellerClientSerializer(StatisticClientSerializer):

    class Meta:
        model = SellerCardEggs
        fields = "__all__"


class StatisticLogicClientSerializer(StatisticClientSerializer):

    class Meta:
        model = LogicCardEggs
        fields = "__all__"


class StatisticClientSimpleSerializer(serializers.ModelSerializer):
    balance = BalanceBaseClientEggsSimpleSerializer(
        source="cur_balance",
        many=True,
    )
    name = serializers.ReadOnlyField(source="requisites_name")
    percent = serializers.SerializerMethodField()

    def get_percent(self, instance):
        result = {}
        for bal in instance.cur_balance.all():
            if bal:
                if bal.pay_limit and bal.pay_limit_cash:
                    try:
                        if bal.balance < 0:
                            percent = (
                                bal.balance / (bal.pay_limit + bal.pay_limit_cash) * 100
                            )
                        else:
                            percent = (bal.balance / 10000000) * 100
                        result[bal.entity.inn] = percent
                    except ZeroDivisionError:
                        raise custom_error(
                            f"В балансе {bal.pk}, модели {instance} лимиты равны "
                            "в сумме 0, проставьте данные для получения статистики."
                        )
                else:
                    raise custom_error(
                        f"В балансе {bal.pk}, модели {instance} не установлены лимиты, "
                        "проставьте их для получения статистики."
                    )
        return result


class StatisticBuyerClientSimpleSerializer(StatisticClientSimpleSerializer):

    class Meta:
        model = BuyerCardEggs
        fields = ["inn", "balance", "name", "percent"]


class StatisticSellerClientSimpleSerializer(StatisticClientSimpleSerializer):

    class Meta:
        model = SellerCardEggs
        fields = ["inn", "balance", "name", "percent"]


class StatisticLogicClientSimpleSerializer(StatisticClientSimpleSerializer):

    class Meta:
        model = LogicCardEggs
        fields = ["inn", "balance", "name", "percent"]
