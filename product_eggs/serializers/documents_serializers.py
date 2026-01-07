from rest_framework import serializers

from product_eggs.models.documents import (
    DocumentsDealEggsModel,
    DocumentsContractEggsModel,
)
from product_eggs.serializers.originals_serializers import OriginsDealEggsSerializer


class DocumentsDealEggsSerializer(serializers.ModelSerializer):

    class Meta:
        model = DocumentsDealEggsModel
        fields = "__all__"


class DocumentsContractEggsSerializer(serializers.ModelSerializer):

    class Meta:
        model = DocumentsContractEggsModel
        fields = "__all__"


class DocumentsDeleteJsonSerializer(serializers.Serializer):
    json_key = serializers.CharField()
    cash = serializers.BooleanField()
    client_type = serializers.CharField()


class DocumentsPaymentOneCJsonSerializer(serializers.Serializer):
    document_date = serializers.DateField(
        input_formats=["%d.%m.%Y %H:%M:%S", "iso-8601"], required=False
    )
    number = serializers.CharField()
    pay_quantity = serializers.FloatField()
    client_inn = serializers.CharField()
    client_type = serializers.CharField()
    payment_type = serializers.CharField()
    entity = serializers.CharField()
    contract_code_1C = serializers.CharField()
    client_kpp = serializers.CharField()
    upd_number = serializers.CharField()


class OneCSerializer(serializers.Serializer):
    token = serializers.CharField()
    tmp_json = serializers.JSONField()
    id_from_1c = serializers.CharField()
    year_from_1c = serializers.CharField()


class DocumentsGetPaymentsSerializer(serializers.Serializer):
    cur_date = serializers.DateField(
        input_formats=["%Y-%m-%d", "iso-8601"], required=False
    )
    client_type = serializers.CharField()


class DocumentsGetFinanceSerializer(serializers.Serializer):
    client_type = serializers.CharField()
    client_inn = serializers.CharField()


class DocumentsDealGetEggsSerializer(serializers.ModelSerializer):
    origins_detail = OriginsDealEggsSerializer(read_only=True, source="origins")

    class Meta:
        model = DocumentsDealEggsModel
        fields = [
            "id",
            "payment_for_contract",
            "payment_order_incoming",
            "payment_order_outcoming",
            "account_to_buyer",
            "specification_seller",
            "account_to_seller",
            "account_to_seller",
            "application_contract_logic",
            "account_to_logic",
            "UPD_incoming",
            "product_invoice_from_seller",
            "account_invoicing_from_buyer",
            "product_invoice_from_buyer",
            "veterinary_certificate_buyer",
            "veterinary_certificate_seller",
            "UPD_logic",
            "international_deal_CMR",
            "international_deal_TTN_seller",
            "product_invoice_logic",
            "payment_order_outcoming_logic",
            "international_deal_TTN_buyer",
            "specification_buyer",
            "edo_buyer_documents",
            "edo_logic_documents",
            "logic_act",
            "logic_invoice",
            "logic_torg12",
            "seller_torg12",
            "seller_torg2",
            "seller_cliam",
            "origins",
            "origins_detail",
            "UPD_outgoing",
            "UPD_outgoing_signed",
            "edo_seller_documents",
            "invoice_for_additional_payment",
            "account_invoicing_logic",
            "account_invoicing_from_seller",
            "payment_order_outcoming_bool",
        ]
