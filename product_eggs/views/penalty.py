from rest_framework import status, viewsets
from rest_framework import permissions
from rest_framework.decorators import action
from rest_framework.response import Response

from product_eggs.models.base_deal import BaseDealEggsModel
from product_eggs.permissions.validate_user import eq_requestuser_is_customuser
from product_eggs.serializers.penalty_serializers import (
    LogPenaltySerializer,
    PenaltySerializer,
)
from product_eggs.services.buyer_pay_penalty import BuyerPayPenaltyStartSend
from product_eggs.services.data_class.penalty import PenaltyBuyerData
from product_eggs.services.validationerror import custom_error


class PenaltyModelViewSet(viewsets.ViewSet):
    """ """

    queryset = BaseDealEggsModel.objects.select_related(
        "documents",
        "documents__penalty_log",
    )
    permission_classes = [permissions.IsAuthenticated]

    @action(
        detail=True,
        methods=["post"],
    )
    def send_buyer_penalty(self, request, pk=None) -> Response:
        """
        1. save email
        2. save contract data
        3. save deal_doc data
        """
        serializer = PenaltySerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = eq_requestuser_is_customuser(self.request.user)

        if deal := self.queryset.filter(pk=pk).first():
            send_data = PenaltyBuyerData(
                text=serializer.validated_data.get("text"),
                email=serializer.validated_data.get("email"),
                contract_data=serializer.validated_data.get("contract_data"),
                deal_data=serializer.validated_data.get("deal_data"),
            )
            srv = BuyerPayPenaltyStartSend(
                deal=deal,
                send_data=send_data,
                sender=user,
            )
            srv.send_email_task()
            return Response(status=status.HTTP_200_OK)

        raise custom_error(
            text_error="Ошибка входных данных",
            status_code_error=400,
        )

    @action(
        detail=True,
        methods=["get"],
    )
    def get_log(self, request, pk=None) -> Response:
        if deal := self.queryset.filter(pk=pk).first():
            if deal.documents:
                if log := deal.documents.penalty_log:
                    serializer = LogPenaltySerializer(log)
                    return Response(
                        serializer.data,
                        status=status.HTTP_200_OK,
                    )

        return Response(status=status.HTTP_404_NOT_FOUND)
