from django.core.exceptions import ObjectDoesNotExist
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import permissions, status, filters
from rest_framework.response import Response
from rest_framework.decorators import action
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from product_eggs.models.base_client import BuyerCardEggs, SellerCardEggs, LogicCardEggs
from product_eggs.models.documents import DocumentsContractEggsModel
from product_eggs.models.requisites import RequisitesEggs
from product_eggs.permissions.base_card_permissions import (
    check_create_base_card_user_permission,
    check_create_base_card_user_permission_for_logic,
)
from product_eggs.serializers.base_client_serializers import (
    BuyerCardEggsPlusRequisitesSerializer,
    ClientBulkUpdateSerializer,
    LogicCardEggsListSerializer,
    SellerCardEggsDetailSerializer,
    BuyerCardEggsDetailSerializer,
    LogicCardEggsDetailSerializer,
    SellerCardEggsPlusRequisitesSerializer,
)
from product_eggs.models.custom_model_viewset import (
    CustomModelViewSet,
    CustomModelPagination,
)
from product_eggs.permissions.validate_user import eq_requestuser_is_customuser
from product_eggs.services.validationerror import custom_error
from users.models import CustomUser


class ClientCardModelView(CustomModelViewSet):
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = CustomModelPagination
    filter_backends = [filters.SearchFilter, DjangoFilterBackend]
    search_fields = ["requisites__name", "inn"]

    def list(self, request, *args, **kwargs):
        search_param = request.query_params.get("manager", None)

        if search_param:
            if search_param == "no_one":
                queryset = self.get_queryset().filter(manager=None)
            else:
                queryset = self.get_queryset().filter(manager=search_param)
        else:
            queryset = self.filter_queryset(self.get_queryset())

        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED,
            headers=headers,
        )

    def perform_create(self, serializer):
        check_create_base_card_user_permission(
            eq_requestuser_is_customuser(self.request.user)
        )
        serializer.validated_data["documents_contract"] = (
            DocumentsContractEggsModel.objects.create()
        )

        try:
            serializer.validated_data["requisites"] = RequisitesEggs.objects.get(
                inn=serializer.validated_data["inn"]
            )
        except ObjectDoesNotExist as e:
            raise custom_error(f"reqisites with current inn does not exists {e}", 433)
        serializer.is_valid(raise_exception=True)
        serializer.save()

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop("partial", False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)


class SellerCardEggsViewSet(ClientCardModelView):
    queryset = (
        SellerCardEggs.objects.all()
        .select_related(
            "requisites",
            "documents_contract",
            "manager",
            "guest",
        )
        .prefetch_related(
            "contact_person",
            "cur_balance",
        )
    )
    serializer_class = SellerCardEggsDetailSerializer

    @swagger_auto_schema(
        request_body=ClientBulkUpdateSerializer,
        responses={
            200: openapi.Response("Success"),
            400: "Invalid data",
        },
    )
    @action(detail=False, methods=["patch"])
    def bulk_update(self, request, *args, **kwargs):
        try:
            serializer = ClientBulkUpdateSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            manager = CustomUser.objects.get(pk=serializer.validated_data["manager_id"])
            client_id_list = serializer.validated_data["clients_id_list"]
            for client_id in client_id_list:
                client = SellerCardEggs.objects.get(pk=client_id)
                client.manager = manager
                client.save()
            return Response(status=status.HTTP_200_OK)
        except Exception as e:
            raise custom_error(f"{e}", 433)

    @action(detail=False, methods=["get"])
    def list_inn(self, request, *args, **kwargs):
        data = self.queryset.values_list("inn", flat=True)
        return Response(data)


class BuyerCardEggsViewSet(ClientCardModelView):
    queryset = (
        BuyerCardEggs.objects.all()
        .select_related(
            "requisites",
            "documents_contract",
            "manager",
            "guest",
        )
        .prefetch_related(
            "contact_person",
            "cur_balance",
        )
    )
    serializer_class = BuyerCardEggsDetailSerializer

    @swagger_auto_schema(
        request_body=ClientBulkUpdateSerializer,
        responses={
            200: openapi.Response("Success"),
            400: "Invalid data",
        },
    )
    @action(detail=False, methods=["patch"])
    def bulk_update(self, request, *args, **kwargs):
        try:
            serializer = ClientBulkUpdateSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            manager = CustomUser.objects.get(pk=serializer.validated_data["manager_id"])
            for client_id in serializer.validated_data["clients_id_list"]:
                client = BuyerCardEggs.objects.get(pk=client_id)
                client.manager = manager
                client.save()
                return Response(status=status.HTTP_200_OK)
        except Exception as e:
            raise custom_error(f"{e}", 433)

    @action(detail=False, methods=["get"])
    def list_inn(self, request, *args, **kwargs):
        data = self.queryset.values_list("inn", flat=True)
        return Response(data)


class LogicCardEggsViewSet(ClientCardModelView):
    queryset = (
        LogicCardEggs.objects.all()
        .select_related(
            "requisites",
            "documents_contract",
            "manager",
            "guest",
        )
        .prefetch_related(
            "contact_person",
            "cur_balance",
        )
    )
    serializer_class = LogicCardEggsDetailSerializer

    @swagger_auto_schema(
        request_body=ClientBulkUpdateSerializer,
        responses={
            200: openapi.Response("Success"),
            400: "Invalid data",
        },
    )
    @action(detail=False, methods=["patch"])
    def bulk_update(self, request, *args, **kwargs):
        try:
            serializer = ClientBulkUpdateSerializer(data=request.data)
            serializer.is_valid(raise_exception=True)
            manager = CustomUser.objects.get(pk=serializer.validated_data["manager_id"])
            for client_id in serializer.validated_data["clients_id_list"]:
                client = LogicCardEggs.objects.get(pk=client_id)
                client.manager = manager
                client.save()
                return Response(status=status.HTTP_200_OK)
        except Exception as e:
            raise custom_error(f"{e}", 433)

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())

        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=["get"])
    def list_logic_kazual(self, request, pk=None) -> Response:
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = LogicCardEggsListSerializer(queryset, many=True)
        return Response(serializer.data)

    def perform_create(self, serializer):
        check_create_base_card_user_permission_for_logic(
            eq_requestuser_is_customuser(self.request.user)
        )
        serializer.validated_data["documents_contract"] = (
            DocumentsContractEggsModel.objects.create()
        )

        try:
            serializer.validated_data["requisites"] = RequisitesEggs.objects.get(
                inn=serializer.validated_data["inn"]
            )
        except ObjectDoesNotExist as e:
            raise custom_error(f"reqisites with current inn does not exists {e}", 433)
        serializer.is_valid(raise_exception=True)
        serializer.save()


class GetUserCardEggsViewSet(CustomModelViewSet):
    queryset = SellerCardEggs.objects.all()
    serializer_class = SellerCardEggsPlusRequisitesSerializer
    http_method_names = ["get"]

    def list(self, request, *args, **kwargs) -> Response:
        if isinstance(self.request.user, CustomUser):
            if self.request.user.role == "10":
                seller_queryset = SellerCardEggs.objects.filter(
                    guest=self.request.user
                ).select_related("requisites", "documents_contract")
                buyer_queryset = BuyerCardEggs.objects.filter(
                    guest=self.request.user
                ).select_related("requisites", "documents_contract")
            else:
                seller_queryset = SellerCardEggs.objects.filter(
                    manager=self.request.user
                ).select_related("requisites", "documents_contract")
                buyer_queryset = BuyerCardEggs.objects.filter(
                    manager=self.request.user
                ).select_related("requisites", "documents_contract")
        else:
            return Response(
                "Check entry data or user",
                status=status.HTTP_200_OK,
            )

        seller_serializer = SellerCardEggsPlusRequisitesSerializer(
            seller_queryset, many=True
        )
        buyer_serializer = BuyerCardEggsPlusRequisitesSerializer(
            buyer_queryset, many=True
        )
        return Response(
            {"sellers": seller_serializer.data, "buyers": buyer_serializer.data},
            status=status.HTTP_200_OK,
        )
