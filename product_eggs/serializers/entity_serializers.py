from rest_framework import serializers

from product_eggs.models.entity import EntityEggs
from product_eggs.serializers.base_deal_serializers import BaseDealEggsSerializer


class EntityEggsModelSerializer(serializers.ModelSerializer):

    class Meta:
        model = EntityEggs
        fields = '__all__'


class EntityEggsDealsModelSerializer(serializers.ModelSerializer):
    debt_deals = BaseDealEggsSerializer(
        source='deal_queryset', many=True)  # TODO fix all fields

    class Meta:
        model = EntityEggs
        fields = '__all__'
        # fields = ['pk', 'queryset', 'debt_deals']
