from rest_framework import serializers

from product_eggs.models.email_log import EmailLog


class PenaltySerializer(serializers.Serializer):
    text = serializers.CharField()
    email = serializers.CharField()
    contract_data = serializers.CharField()
    deal_data = serializers.CharField()


class LogPenaltySerializer(serializers.ModelSerializer):

    class Meta:
        model = EmailLog
        fields = "__all__"
