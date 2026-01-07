from rest_framework import serializers

from product_eggs.models.additional_expense import AdditionalExpenseEggs
from product_eggs.serializers.base_deal_serializers import SimpleIdBaseDealSerializer


class AdditionalExpenseOnlyJsonSerializer(serializers.ModelSerializer):
    deal_id = SimpleIdBaseDealSerializer(
        source='base_deal_model', read_only=True)

    class Meta:
        model = AdditionalExpenseEggs
        fields = ["id", "expense_detail_json", "deal_id"]
