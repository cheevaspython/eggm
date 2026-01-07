from typing import OrderedDict

from django.db import transaction
from rest_framework.decorators import action
from rest_framework import permissions
from rest_framework.exceptions import status
from rest_framework.response import Response

from product_eggs.models.custom_model_viewset import CustomModelViewSet
from product_eggs.models.documents import (
    DocumentsDealEggsModel,
)
from product_eggs.serializers.documents_serializers import (
    OneCSerializer,
)
from product_eggs.services.one_c.abs_error import ApplicationError
from product_eggs.services.one_c.interactor import OneCInteractor
from product_eggs.services.one_c.interactor_delete import OneCDeleteInteractor
from product_eggs.services.validationerror import custom_error
from websocket.middleware import get_model_1c


class OneCDocumentsViewSet(CustomModelViewSet):
    queryset = DocumentsDealEggsModel.objects.all()
    serializer_class = OneCSerializer
    http_method_names = ["post"]
    permission_classes = [permissions.AllowAny]

    @action(
        methods=["post"],
        detail=False,
    )
    def single_sync(self, request, *args, **kwargs) -> Response:
        serializer = OneCSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        if isinstance(serializer.validated_data, OrderedDict):
            user = get_model_1c(serializer.validated_data["token"])
            try:
                return OneCInteractor(
                    validated_data=serializer.validated_data,
                    user=user,
                ).single_sync()
            except ApplicationError as e:
                raise custom_error(
                    text_error=e.message,
                    status_code_error=409,
                )
        raise custom_error(
            text_error="Ошибка входных данных",
            status_code_error=409,
        )

    @action(
        methods=["post"],
        detail=False,
    )
    def delete_document(self, request, *args, **kwargs) -> Response:
        serializer = OneCSerializer(data=request.data, many=True)
        serializer.is_valid(raise_exception=True)

        if isinstance(serializer.validated_data, list):
            with transaction.atomic():
                for val_data in serializer.validated_data:
                    if isinstance(val_data, OrderedDict):
                        user = get_model_1c(val_data["token"])
                        try:
                            OneCDeleteInteractor(
                                validated_data=val_data,
                                user=user,
                            ).single_delete()
                        except ApplicationError as e:
                            raise custom_error(
                                text_error=e.message,
                                status_code_error=409,
                            )
            return Response(status=status.HTTP_200_OK)
        raise custom_error(
            text_error="Ошибка входных данных",
            status_code_error=409,
        )

    @action(
        detail=False,
        methods=["post"],
    )
    def multy(self, request, pk=None) -> Response | None:
        return
        serializer = OneCSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        if isinstance(serializer.validated_data, OrderedDict):
            user = get_model_1c(serializer.validated_data["token"])
            try:
                return OneCInteractor(
                    validated_data=serializer.validated_data,
                    user=user,
                ).mutli_sync()
            except ApplicationError as e:
                raise custom_error(
                    text_error=e.message,
                    status_code_error=409,
                )
        raise custom_error(
            text_error="Ошибка входных данных",
            status_code_error=409,
        )
