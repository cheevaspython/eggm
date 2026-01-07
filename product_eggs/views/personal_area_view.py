from collections import OrderedDict
from rest_framework.decorators import action
from rest_framework import permissions, viewsets, status
from rest_framework.response import Response

from config.settings import ENTITY_BOOK
from product_eggs.models.base_deal import BaseDealEggsModel
from product_eggs.permissions.validate_user import (
    can_edit_deal_super_user,
    can_watch_manager_balance,
    managers,
)
from product_eggs.serializers.base_deat_personal_area import DealSalarySerializer
from product_eggs.serializers.personal_area_serializers import (
    DataForPersonAllAreaSerializer,
    DataForPersonAreaSerializer,
    IssuanceSalarySerializer,
)
from product_eggs.services.personal_area import (
    IssuanceSalary,
    PersonalSalaryBalanceService,
    get_current_personal_manager_balance,
)
from product_eggs.services.personal_area_all import get_deals_for_salary
from product_eggs.services.validationerror import custom_error
from users.models import CustomUser


class PersonalAreaModelViewSet(viewsets.ViewSet):
    queryset = BaseDealEggsModel.objects.all()
    permission_classes = [permissions.IsAuthenticated]

    @action(detail=True, methods=["patch"])
    def get_personal_wage_balance(self, request, pk=None) -> Response:
        serializer = DataForPersonAreaSerializer(data=request.data, partial=True)
        serializer.is_valid()
        if isinstance(serializer.validated_data, OrderedDict):
            if pk == "0":
                if isinstance(self.request.user, CustomUser):
                    personal_balanse_service = PersonalSalaryBalanceService(
                        serializer.validated_data["start_date"],
                        serializer.validated_data["end_date"],
                        self.request.user,
                        ENTITY_BOOK,
                    )
                    result = personal_balanse_service.main()
                    return Response(result)
            else:
                if self.request.user in can_watch_manager_balance():
                    try:
                        cur_manager = CustomUser.objects.get(pk=pk)
                        personal_balanse_service = PersonalSalaryBalanceService(
                            serializer.validated_data["start_date"],
                            serializer.validated_data["end_date"],
                            cur_manager,
                            ENTITY_BOOK,
                        )
                        result = personal_balanse_service.main()
                        return Response(result)
                    except Exception as e:
                        raise custom_error(
                            f"error in get_personal_wage_balance, \
                                    current manager get {e}",
                            433,
                        )
                else:
                    raise custom_error("Permission denied", 435)
        raise custom_error("wrong data in get_personal_wage_balance", 433)

    @action(detail=False, methods=["post"])
    def all_salary_for_period(self, request, pk=None) -> Response:
        serializer = DataForPersonAllAreaSerializer(
            data=request,
            partial=True,
        )
        serializer.is_valid()
        deals_in_period = get_deals_for_salary(
            start_date=serializer.validated_data["start_date"],
            end_date=serializer.validated_data["end_date"],
        )
        serializer = DealSalarySerializer(deals_in_period, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=["patch"])
    def issuance_salary(self, request, pk=None) -> Response:
        serializer = IssuanceSalarySerializer(data=request.data, partial=True)
        serializer.is_valid()
        if isinstance(serializer.validated_data, OrderedDict):
            if self.request.user in can_edit_deal_super_user():
                salary_srv = IssuanceSalary(
                    serializer.validated_data, self.request.user
                )
                salary_srv.main()
                return Response(status=status.HTTP_200_OK)
            else:
                raise custom_error("Permission denied", 435)
        raise custom_error("wrong data in issuance_salary view", 433)

    @action(detail=True, methods=["get"])
    def get_kazual_manager_balance(self, request, pk=None) -> Response:
        # self balance
        if pk == "0":
            if self.request.user in managers():
                get_current_personal_manager_balance(self.request.user)
                return Response(
                    data=get_current_personal_manager_balance(self.request.user),
                    status=status.HTTP_200_OK,
                )
            else:
                return Response("", status.HTTP_423_LOCKED)
        # any manager -> for directors
        else:
            if self.request.user in can_watch_manager_balance():
                cur_user = CustomUser.objects.get(pk=pk)
                return Response(
                    data=get_current_personal_manager_balance(cur_user),
                    status=status.HTTP_200_OK,
                )
            else:
                return Response("", status.HTTP_423_LOCKED)


class PersonalAreaTestViewSet(viewsets.ViewSet):
    queryset = BaseDealEggsModel.objects.all()
    # permission_classes = [permissions.IsAuthenticated]

    @action(detail=False, methods=["post"])
    def all_salary_for_period(self, request, pk=None) -> Response:
        serializer = DataForPersonAllAreaSerializer(
            data=request.data,
            partial=True,
        )
        serializer.is_valid(raise_exception=True)
        deals_in_period = get_deals_for_salary(
            start_date=serializer.validated_data["start_date"],
            end_date=serializer.validated_data["end_date"],
        )
        serializer = DealSalarySerializer(deals_in_period, many=True)
        return Response(serializer.data)
