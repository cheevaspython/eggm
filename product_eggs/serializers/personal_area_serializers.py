from rest_framework import serializers


class DataForPersonAreaSerializer(serializers.Serializer):
    start_date = serializers.DateField(
        input_formats=["%Y-%m-%d", "iso-8601"], required=False
    )
    end_date = serializers.DateField(
        input_formats=["%Y-%m-%d", "iso-8601"], required=False
    )


class DataForPersonAllAreaSerializer(serializers.Serializer):
    start_date = serializers.DateField(
        input_formats=["%Y-%m-%d", "iso-8601"],
    )
    end_date = serializers.DateField(
        input_formats=["%Y-%m-%d", "iso-8601"],
    )


class IssuanceSalarySerializer(serializers.Serializer):
    date = serializers.CharField()
    entity = serializers.CharField()
    description = serializers.CharField()
    manager_id = serializers.CharField()
    pay_quantity = serializers.FloatField()
