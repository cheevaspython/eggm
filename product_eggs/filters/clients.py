from django_filters import rest_framework as filters

from product_eggs.models.base_client import LogicCardEggs, SellerCardEggs, BuyerCardEggs


class ClientCardFilter(filters.FilterSet):
    manager = filters.BooleanFilter(field_name="manager", method="filter_manager")

    class Meta:
        model = SellerCardEggs | BuyerCardEggs | LogicCardEggs
        fields = ["manager"]

    def filter_manager(self, queryset, name, value):
        if value is None:  # Если значение None, возвращаем записи с manager=None
            return queryset.filter(manager__isnull=True)
        return queryset
