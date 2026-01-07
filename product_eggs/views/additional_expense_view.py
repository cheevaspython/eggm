import logging
from dataclasses import asdict
from datetime import datetime
from typing import OrderedDict
from django.db import transaction

from rest_framework import status, viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response

from product_eggs.serializers.additional_expense_serializers import (
    AdditionalExpenseEditDeleteSerializer,
    AdditionalExpenseSerializer
)
from product_eggs.models.additional_expense import AdditionalExpenseEggs
from product_eggs.services.additional_exp_service import (
    add_json_pay_to_additionalexp, parse_additional_tmp_json,
    parse_additional_tmp_multi_json, put_additional_logic,
    sub_json_data_from_additionalexp
)
from product_eggs.services.data_class.data_class import AdditionalExpenseEditData
from product_eggs.services.validationerror import custom_error

logger = logging.getLogger('debug_log')


class AdditionalExpenseEggsModelViewSet(viewsets.ViewSet):
    queryset = AdditionalExpenseEggs.objects.all()
    permission_classes = [permissions.IsAuthenticated]

    def list(self, request):
        serializer = AdditionalExpenseSerializer(self.queryset, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(detail=True, methods=['patch'])
    def update_expense(self, request, pk=None) -> Response:
        instance = AdditionalExpenseEggs.objects.get(pk=pk)
        serializer = AdditionalExpenseSerializer(
            instance, data=request.data, partial=True
        )
        serializer.is_valid()

        if isinstance(serializer.validated_data, OrderedDict):
            if data_for_save := parse_additional_tmp_json(
                    serializer.validated_data):
                serializer.save()

                if data_for_save.logic:
                    instance = put_additional_logic(instance, data_for_save)

                elif data_for_save.bonus:
                    instance.expense_detail_json.update(
                        {str(datetime.today()): asdict(data_for_save)}
                    )
                    instance.bonus = float(data_for_save.expense)
                elif data_for_save.cash:
                    instance.expense_detail_json.update(
                        {str(datetime.today()): asdict(data_for_save)}
                    )
                    instance.expense_total_form_2 += float(
                        data_for_save.expense)
                elif not data_for_save.cash:
                    instance.expense_detail_json.update(
                        {str(datetime.today()): asdict(data_for_save)}
                    )
                    instance.expense_total_form_1 += float(
                        data_for_save.expense)
                else:
                    raise custom_error(
                        'error in update_expense, type tmp json error', 433)

                instance.tmp_json = {}
                instance.save()
                return Response(status=status.HTTP_200_OK)

            elif parse_additional_tmp_multi_json(instance, serializer.validated_data):
                return Response(status=status.HTTP_200_OK)
            else:
                serializer.save()
                return Response(status=status.HTTP_200_OK)

        return Response('Wrong tmp_json', status=status.HTTP_400_BAD_REQUEST)

    @transaction.atomic
    @action(detail=True, methods=['patch'])
    def edit_expense(self, request, pk=None) -> Response:
        instance = AdditionalExpenseEggs.objects.get(pk=pk)
        serializer = AdditionalExpenseSerializer(
            instance, data=request.data, partial=True
        )
        serializer.is_valid()
        serializer_edit = AdditionalExpenseEditDeleteSerializer(
            data=request.data)
        serializer_edit.is_valid()

        if isinstance(serializer.validated_data, OrderedDict) \
                and isinstance(serializer_edit.validated_data, OrderedDict):
            edit_dataclass_data = AdditionalExpenseEditData(
                **serializer_edit.validated_data)

            if edit_dataclass_data.action == 'edit':
                if data_for_save := parse_additional_tmp_json(
                        serializer.validated_data):
                    instance = sub_json_data_from_additionalexp(
                        instance, edit_dataclass_data.key_json)

                    if data_for_save.logic:
                        instance = put_additional_logic(
                            instance, data_for_save)
                        # instance.logic_pay = float(data_for_save.expense)
                    elif data_for_save.bonus:
                        instance.bonus = float(data_for_save.expense)
                    elif data_for_save.cash:
                        instance.expense_total_form_2 += float(
                            data_for_save.expense)
                    elif not data_for_save.cash:
                        instance.expense_total_form_1 += float(
                            data_for_save.expense)
                    else:
                        raise custom_error(
                            'error in edit_expense, type tmp json error', 433)

                    instance.expense_detail_json[edit_dataclass_data.key_json] = asdict(
                        data_for_save)
                    instance.tmp_json = {}
                    instance.save()
                    return Response(status=status.HTTP_200_OK)

            elif edit_dataclass_data.action == 'delete':
                instance = sub_json_data_from_additionalexp(
                    instance, edit_dataclass_data.key_json)
                instance.expense_detail_json.pop(edit_dataclass_data.key_json)
                instance.save()
                return Response(status=status.HTTP_200_OK)

            elif edit_dataclass_data.action == 'pay':
                instance = add_json_pay_to_additionalexp(
                    instance, edit_dataclass_data.key_json)
                instance.save()
                return Response(status=status.HTTP_200_OK)

            else:
                logger.debug(
                    f'error in edit_expense, exp №{instance.pk}, \
                     data: {serializer.data}, edit_data: {serializer_edit.data}'
                )
                raise custom_error(
                    'error in edit_expense', 433)

        return Response('Wrong tmp_json', status=status.HTTP_400_BAD_REQUEST)
