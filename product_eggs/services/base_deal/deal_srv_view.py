from collections import OrderedDict
from dataclasses import asdict
from datetime import datetime

from django.db import transaction
from rest_framework import status
from rest_framework.response import Response

from product_eggs.models.base_deal import BaseDealEggsModel
from product_eggs.services.base_deal.deal_services import (
    base_deal_edit_saver,
    check_for_delivery_logic,
    delivery_by_client,
    delivery_edit_service,
)
from product_eggs.services.dates_check import validate_datas_for_positive
from product_eggs.services.validation.validation_of_mass_egg import ValidationMassEggs
from product_eggs.models.comment import CommentEggs
from product_eggs.permissions.apps_permission import USER_ROLES_SUPER
from product_eggs.serializers.comments_serializers import CommentEggSerializer
from product_eggs.services.comments import parse_comment_tmp_json
from product_eggs.services.validationerror import custom_error
from users.models import CustomUser


@transaction.atomic
def patch_deal_comment_view(instance: BaseDealEggsModel, request_data) -> Response:
    from product_eggs.serializers.base_deal_serializers import BaseDealEggsSerializer

    serializer = BaseDealEggsSerializer(instance, data=request_data.data, partial=True)
    serializer_comment = CommentEggSerializer(data=request_data.data)
    serializer_comment.is_valid(raise_exception=True)
    try:
        if isinstance(serializer_comment.validated_data, OrderedDict):
            if serializer_comment.validated_data["tmp_json"]:
                if data_for_save := parse_comment_tmp_json(
                    serializer_comment.validated_data, request_data.user
                ):
                    serializer_comment.save()
                    if not instance.comment_json:
                        instance.comment_json = CommentEggs.objects.create()
                        instance.save()  # TODO
                    instance.comment_json.comment_body_json.update(
                        {str(datetime.today()): asdict(data_for_save)}
                    )
                    instance.comment_json.tmp_json = {}
                    instance.comment_json.save()

            serializer.is_valid(raise_exception=True)
            check_for_delivery_logic(instance, serializer.validated_data)
            if isinstance(serializer.validated_data, OrderedDict):
                # if delivery_by_buyer or delivery_by_seller
                delivery_by_client(instance, serializer, loger=False)
                try:
                    if serializer.validated_data["entity"]:
                        if request_data.user.permission_status == "2":
                            pass
                        else:
                            raise custom_error("Permission denied", 435)
                except KeyError:
                    pass
                entry_mass = ValidationMassEggs(serializer.validated_data)
                entry_mass.start_validate_mass()
                if isinstance(request_data.user, CustomUser):
                    if request_data.user.role in USER_ROLES_SUPER:
                        pass
                    else:
                        validate_datas_for_positive(serializer.validated_data)
                instance = delivery_edit_service(instance, serializer.validated_data)
            instance = base_deal_edit_saver(
                instance, serializer.data, request_data.user
            )
            serializer = BaseDealEggsSerializer(
                instance, data=request_data.data, partial=True
            )
            serializer.is_valid(raise_exception=True)
            serializer.save()
            return Response(status=status.HTTP_200_OK)
        else:
            raise custom_error("Нельзя редактировать сделку без комментария!!")
    except KeyError:
        raise custom_error("Нельзя редактировать сделку без комментария!")
