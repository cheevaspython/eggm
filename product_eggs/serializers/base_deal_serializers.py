from rest_framework import serializers

from product_eggs.models.base_deal import BaseDealEggsModel
from product_eggs.serializers.comments_serializers import CommentEggWsSerializer
from product_eggs.serializers.documents_serializers import (
    DocumentsDealGetEggsSerializer,
)
from product_eggs.services.base_deal.deal_services import (
    calc_sebes,
    get_sum_buyer,
    get_sum_seller,
)
from product_eggs.services.base_deal.finance_discipline import FinanceDiscipline
from product_eggs.services.constants import EGGS_CATS


class SimpleIdBaseDealSerializer(serializers.ModelSerializer):
    class Meta:
        model = BaseDealEggsModel
        fields = ["id"]


class CalculateEggsSerializer(serializers.ModelSerializer):
    delivery_date_from_seller = serializers.DateField(
        input_formats=["%d/%m/%Y", "%d.%m.%Y", "iso-8601"], required=False
    )
    delivery_date_to_buyer = serializers.DateField(
        input_formats=["%d/%m/%Y", "%d.%m.%Y", "iso-8601"], required=False
    )
    rounded_margin = serializers.SerializerMethodField()

    def get_rounded_margin(self, instance):
        return "{:.2f}".format(instance.margin)

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        for i in EGGS_CATS:
            if instance.__dict__[i]:
                representation[i] = int(instance.__dict__[i]) / 10
        return representation

    class Meta:
        model = BaseDealEggsModel
        fields = [
            "id",
            "status",
            "comment",
            "note_calc",
            "application_from_buyer",
            "application_from_seller",
            "buyer",
            "seller",
            "owner",
            "additional_expense",
            "extra_manager_sell",
            "extra_manager_buy",
            "cash",
            "import_application",
            "calc_to_confirm",
            "id_from_1c",
            "year_from_1c",
            "stock_deal",
            "delivery_cost",
            "delivery_by_seller",
            "delivery_by_buyer",
            "delivery_form_payment",
            "delivery_type_of_payment",
            "delivery_date_from_seller",
            "delivery_date_to_buyer",
            "loading_address",
            "unloading_address",
            "upd_incoming_1c",
            "upd_outgoing_1c",
            "postponement_pay_for_us",
            "postponement_pay_for_buyer",
            "margin",
            "subtruct_delivery",
            "rounded_margin",
            "shtamp_cB_white",
            "shtamp_cB_cream",
            "shtamp_cB_brown",
            "shtamp_c0_white",
            "shtamp_c0_cream",
            "shtamp_c0_brown",
            "shtamp_c1_white",
            "shtamp_c1_cream",
            "shtamp_c1_brown",
            "shtamp_c2_white",
            "shtamp_c2_cream",
            "shtamp_c2_brown",
            "shtamp_c3_white",
            "shtamp_c3_cream",
            "shtamp_c3_brown",
            "shtamp_dirt",
            "c0_box_size",
            "c1_box_size",
            "cB_white",
            "cB_cream",
            "cB_brown",
            "seller_cB_white_cost",
            "seller_cB_cream_cost",
            "seller_cB_brown_cost",
            "buyer_cB_white_cost",
            "buyer_cB_cream_cost",
            "buyer_cB_brown_cost",
            "c0_white",
            "c0_cream",
            "c0_brown",
            "seller_c0_white_cost",
            "seller_c0_cream_cost",
            "seller_c0_brown_cost",
            "buyer_c0_white_cost",
            "buyer_c0_cream_cost",
            "buyer_c0_brown_cost",
            "c1_white",
            "c1_cream",
            "c1_brown",
            "seller_c1_white_cost",
            "seller_c1_cream_cost",
            "seller_c1_brown_cost",
            "buyer_c1_white_cost",
            "buyer_c1_cream_cost",
            "buyer_c1_brown_cost",
            "c2_white",
            "c2_cream",
            "c2_brown",
            "seller_c2_white_cost",
            "seller_c2_cream_cost",
            "seller_c2_brown_cost",
            "buyer_c2_white_cost",
            "buyer_c2_cream_cost",
            "buyer_c2_brown_cost",
            "c3_white",
            "c3_cream",
            "c3_brown",
            "seller_c3_white_cost",
            "seller_c3_cream_cost",
            "seller_c3_brown_cost",
            "buyer_c3_white_cost",
            "buyer_c3_cream_cost",
            "buyer_c3_brown_cost",
            "cB_white_fermer",
            "cB_cream_fermer",
            "cB_brown_fermer",
            "c0_white_fermer",
            "c0_cream_fermer",
            "c0_brown_fermer",
            "c1_white_fermer",
            "c1_cream_fermer",
            "c1_brown_fermer",
            "dirt",
            "buyer_dirt_cost",
            "seller_dirt_cost",
            "dirt_nasechka",
            "buyer_dirt_nasechka_cost",
            "seller_dirt_nasechka_cost",
        ]


class CalculateEggsNamesSerializer(serializers.ModelSerializer):
    delivery_date_from_seller = serializers.DateField(
        input_formats=["%d/%m/%Y", "%d.%m.%Y", "iso-8601"], required=False
    )
    delivery_date_to_buyer = serializers.DateField(
        input_formats=["%d/%m/%Y", "%d.%m.%Y", "iso-8601"], required=False
    )
    comment_detail = CommentEggWsSerializer(read_only=True, source="comment_json")
    owner_name = serializers.ReadOnlyField(source="owner_name_orm")
    buyer_name = serializers.ReadOnlyField(source="buyer_name_orm")
    seller_name = serializers.ReadOnlyField(source="seller_name_orm")
    seller_manager = serializers.ReadOnlyField(source="seller_manager_orm")
    buyer_manager = serializers.ReadOnlyField(source="buyer_manager_orm")
    app_seller_owner = serializers.ReadOnlyField(source="application_from_seller_orm")
    app_buyer_owner = serializers.ReadOnlyField(source="application_from_buyer_orm")
    sum_buyer = serializers.ReadOnlyField(source="sum_buyer_orm")
    sum_seller = serializers.ReadOnlyField(source="sum_seller_orm")
    expense_total = serializers.ReadOnlyField(source="expense_total_orm")
    expense_bonus = serializers.ReadOnlyField(source="expense_bonus_orm")
    expense_detail_json = serializers.ReadOnlyField(source="expense_detail_json_orm")
    expense_logic_pay = serializers.ReadOnlyField(source="expense_logic_pay_orm")
    expense_logic_name = serializers.ReadOnlyField(source="expense_logic_name_orm")
    rounded_margin = serializers.SerializerMethodField()

    def get_rounded_margin(self, instance):
        return "{:.2f}".format(instance.margin)

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        for i in EGGS_CATS:
            if instance.__dict__[i]:
                representation[i] = int(instance.__dict__[i]) / 10
        return representation

    class Meta:
        model = BaseDealEggsModel
        fields = [
            "id",
            "status",
            "comment",
            "note_calc",
            "comment_json",
            "comment_detail",
            "application_from_buyer",
            "application_from_seller",
            "buyer",
            "seller",
            "owner",
            "subtruct_delivery",
            "calc_to_confirm",
            "additional_expense",
            "extra_manager_sell",
            "extra_manager_buy",
            "is_active",
            "cash",
            "import_application",
            "id_from_1c",
            "year_from_1c",
            "stock_deal",
            "delivery_cost",
            "delivery_by_seller",
            "delivery_by_buyer",
            "delivery_form_payment",
            "delivery_type_of_payment",
            "delivery_date_from_seller",
            "delivery_date_to_buyer",
            "loading_address",
            "unloading_address",
            "upd_incoming_1c",
            "upd_outgoing_1c",
            "postponement_pay_for_us",
            "postponement_pay_for_buyer",
            "margin",
            "rounded_margin",
            "shtamp_cB_white",
            "shtamp_cB_cream",
            "shtamp_cB_brown",
            "shtamp_c0_white",
            "shtamp_c0_cream",
            "shtamp_c0_brown",
            "shtamp_c1_white",
            "shtamp_c1_cream",
            "shtamp_c1_brown",
            "shtamp_c2_white",
            "shtamp_c2_cream",
            "shtamp_c2_brown",
            "shtamp_c3_white",
            "shtamp_c3_cream",
            "shtamp_c3_brown",
            "shtamp_dirt",
            "c0_box_size",
            "c1_box_size",
            "cB_white",
            "cB_cream",
            "cB_brown",
            "seller_cB_white_cost",
            "seller_cB_cream_cost",
            "seller_cB_brown_cost",
            "buyer_cB_white_cost",
            "buyer_cB_cream_cost",
            "buyer_cB_brown_cost",
            "c0_white",
            "c0_cream",
            "c0_brown",
            "seller_c0_white_cost",
            "seller_c0_cream_cost",
            "seller_c0_brown_cost",
            "buyer_c0_white_cost",
            "buyer_c0_cream_cost",
            "buyer_c0_brown_cost",
            "c1_white",
            "c1_cream",
            "c1_brown",
            "seller_c1_white_cost",
            "seller_c1_cream_cost",
            "seller_c1_brown_cost",
            "buyer_c1_white_cost",
            "buyer_c1_cream_cost",
            "buyer_c1_brown_cost",
            "c2_white",
            "c2_cream",
            "c2_brown",
            "seller_c2_white_cost",
            "seller_c2_cream_cost",
            "seller_c2_brown_cost",
            "buyer_c2_white_cost",
            "buyer_c2_cream_cost",
            "buyer_c2_brown_cost",
            "c3_white",
            "c3_cream",
            "c3_brown",
            "seller_c3_white_cost",
            "seller_c3_cream_cost",
            "seller_c3_brown_cost",
            "buyer_c3_white_cost",
            "buyer_c3_cream_cost",
            "buyer_c3_brown_cost",
            "cB_white_fermer",
            "cB_cream_fermer",
            "cB_brown_fermer",
            "c0_white_fermer",
            "c0_cream_fermer",
            "c0_brown_fermer",
            "c1_white_fermer",
            "c1_cream_fermer",
            "c1_brown_fermer",
            "dirt",
            "buyer_dirt_cost",
            "seller_dirt_cost",
            "dirt_nasechka",
            "buyer_dirt_nasechka_cost",
            "seller_dirt_nasechka_cost",
        ] + [
            "owner_name",
            "buyer_name",
            "seller_name",
            "seller_manager",
            "buyer_manager",
            "sum_buyer",
            "sum_seller",
            "expense_total",
            "expense_detail_json",
            "expense_logic_name",
            "expense_logic_pay",
            "expense_bonus",
            "app_buyer_owner",
            "app_seller_owner",
        ]


class CalculateEggsNamesSerializerObserver(serializers.ModelSerializer):
    delivery_date_from_seller = serializers.DateField(
        input_formats=["%d/%m/%Y", "%d.%m.%Y", "iso-8601"], required=False
    )
    delivery_date_to_buyer = serializers.DateField(
        input_formats=["%d/%m/%Y", "%d.%m.%Y", "iso-8601"], required=False
    )
    comment_detail = CommentEggWsSerializer(read_only=True, source="comment_json")
    owner_name = serializers.SerializerMethodField()
    buyer_name = serializers.SerializerMethodField()
    seller_name = serializers.SerializerMethodField()
    seller_manager = serializers.SerializerMethodField()
    buyer_manager = serializers.SerializerMethodField()
    sum_seller = serializers.SerializerMethodField()
    sum_buyer = serializers.SerializerMethodField()
    expense_total = serializers.SerializerMethodField()
    expense_bonus = serializers.SerializerMethodField()
    expense_detail_json = serializers.SerializerMethodField()
    expense_logic_pay = serializers.SerializerMethodField()
    expense_logic_name = serializers.SerializerMethodField()
    rounded_margin = serializers.SerializerMethodField()
    app_seller_owner = serializers.SerializerMethodField()
    app_buyer_owner = serializers.SerializerMethodField()

    def get_app_seller_owner(self, instance):
        return instance.application_from_seller.owner.username

    def get_app_buyer_owner(self, instance):
        return instance.application_from_buyer.owner.username

    def get_expense_bonus(self, instance):
        return instance.additional_expense.bonus

    def get_rounded_margin(self, instance):
        return "{:.2f}".format(instance.margin)

    def get_expense_logic_pay(self, instance):
        return instance.additional_expense.logic_pay

    def get_expense_logic_name(self, instance):
        return instance.additional_expense.logic_name

    def get_expense_total(self, instance):
        return instance.additional_expense.expense_total

    def get_expense_detail_json(self, instance):
        return instance.additional_expense.expense_detail_json

    def get_seller_manager(self, instance):
        return instance.seller.manager.username

    def get_buyer_manager(self, instance):
        return instance.buyer.manager.username

    def get_owner_name(self, instance):
        return instance.owner.username

    def get_buyer_name(self, instance):
        return instance.buyer.requisites.name

    def get_seller_name(self, instance):
        return instance.seller.requisites.name

    def get_sum_seller(self, instance):
        return get_sum_seller(instance)

    def get_sum_buyer(self, instance):
        return get_sum_buyer(instance)

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        for i in EGGS_CATS:
            if instance.__dict__[i]:
                representation[i] = int(instance.__dict__[i]) / 10
        return representation

    class Meta:
        model = BaseDealEggsModel
        fields = [
            "id",
            "status",
            "comment",
            "note_calc",
            "comment_json",
            "comment_detail",
            "application_from_buyer",
            "application_from_seller",
            "buyer",
            "seller",
            "owner",
            "subtruct_delivery",
            "calc_to_confirm",
            "additional_expense",
            "extra_manager_sell",
            "extra_manager_buy",
            "is_active",
            "cash",
            "import_application",
            "id_from_1c",
            "year_from_1c",
            "stock_deal",
            "delivery_cost",
            "delivery_by_seller",
            "delivery_by_buyer",
            "delivery_form_payment",
            "delivery_type_of_payment",
            "delivery_date_from_seller",
            "delivery_date_to_buyer",
            "loading_address",
            "unloading_address",
            "upd_incoming_1c",
            "upd_outgoing_1c",
            "postponement_pay_for_us",
            "postponement_pay_for_buyer",
            "margin",
            "rounded_margin",
            "shtamp_cB_white",
            "shtamp_cB_cream",
            "shtamp_cB_brown",
            "shtamp_c0_white",
            "shtamp_c0_cream",
            "shtamp_c0_brown",
            "shtamp_c1_white",
            "shtamp_c1_cream",
            "shtamp_c1_brown",
            "shtamp_c2_white",
            "shtamp_c2_cream",
            "shtamp_c2_brown",
            "shtamp_c3_white",
            "shtamp_c3_cream",
            "shtamp_c3_brown",
            "shtamp_dirt",
            "c0_box_size",
            "c1_box_size",
            "cB_white",
            "cB_cream",
            "cB_brown",
            "seller_cB_white_cost",
            "seller_cB_cream_cost",
            "seller_cB_brown_cost",
            "buyer_cB_white_cost",
            "buyer_cB_cream_cost",
            "buyer_cB_brown_cost",
            "c0_white",
            "c0_cream",
            "c0_brown",
            "seller_c0_white_cost",
            "seller_c0_cream_cost",
            "seller_c0_brown_cost",
            "buyer_c0_white_cost",
            "buyer_c0_cream_cost",
            "buyer_c0_brown_cost",
            "c1_white",
            "c1_cream",
            "c1_brown",
            "seller_c1_white_cost",
            "seller_c1_cream_cost",
            "seller_c1_brown_cost",
            "buyer_c1_white_cost",
            "buyer_c1_cream_cost",
            "buyer_c1_brown_cost",
            "c2_white",
            "c2_cream",
            "c2_brown",
            "seller_c2_white_cost",
            "seller_c2_cream_cost",
            "seller_c2_brown_cost",
            "buyer_c2_white_cost",
            "buyer_c2_cream_cost",
            "buyer_c2_brown_cost",
            "c3_white",
            "c3_cream",
            "c3_brown",
            "seller_c3_white_cost",
            "seller_c3_cream_cost",
            "seller_c3_brown_cost",
            "buyer_c3_white_cost",
            "buyer_c3_cream_cost",
            "buyer_c3_brown_cost",
            "cB_white_fermer",
            "cB_cream_fermer",
            "cB_brown_fermer",
            "c0_white_fermer",
            "c0_cream_fermer",
            "c0_brown_fermer",
            "c1_white_fermer",
            "c1_cream_fermer",
            "c1_brown_fermer",
            "dirt",
            "buyer_dirt_cost",
            "seller_dirt_cost",
            "dirt_nasechka",
            "buyer_dirt_nasechka_cost",
            "seller_dirt_nasechka_cost",
        ] + [
            "owner_name",
            "buyer_name",
            "seller_name",
            "seller_manager",
            "buyer_manager",
            "sum_buyer",
            "sum_seller",
            "expense_total",
            "expense_detail_json",
            "expense_logic_pay",
            "expense_logic_name",
            "expense_bonus",
            "app_buyer_owner",
            "app_seller_owner",
        ]


class ConfirmedCalculateEggsSerializer(serializers.ModelSerializer):
    delivery_date_from_seller = serializers.DateField(
        input_formats=["%d/%m/%Y", "%d.%m.%Y", "iso-8601"], required=False
    )
    delivery_date_to_buyer = serializers.DateField(
        input_formats=["%d/%m/%Y", "%d.%m.%Y", "iso-8601"], required=False
    )
    rounded_margin = serializers.SerializerMethodField()

    def get_rounded_margin(self, instance):
        return "{:.2f}".format(instance.margin)

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        for i in EGGS_CATS:
            if instance.__dict__[i]:
                representation[i] = int(instance.__dict__[i]) / 10
        return representation

    class Meta:
        model = BaseDealEggsModel
        fields = [
            "id",
            "status",
            "comment",
            "note_calc",
            "note_conf_calc",
            "application_from_buyer",
            "application_from_seller",
            "buyer",
            "seller",
            "owner",
            "entity",
            "current_logic",
            "additional_expense",
            "documents",
            "extra_manager_sell",
            "extra_manager_buy",
            "cash",
            "subtruct_delivery",
            "import_application",
            "calc_ready",
            "logic_confirmed",
            "id_from_1c",
            "year_from_1c",
            "stock_deal",
            "delivery_cost",
            "delivery_by_seller",
            "delivery_by_buyer",
            "delivery_form_payment",
            "delivery_type_of_payment",
            "delivery_date_from_seller",
            "delivery_date_to_buyer",
            "loading_address",
            "unloading_address",
            "upd_incoming_1c",
            "upd_outgoing_1c",
            "logic_our_debt_for_app_contract",
            "logic_our_pay_amount",
            "postponement_pay_for_us",
            "postponement_pay_for_buyer",
            "margin",
            "rounded_margin",
            "shtamp_cB_white",
            "shtamp_cB_cream",
            "shtamp_cB_brown",
            "shtamp_c0_white",
            "shtamp_c0_cream",
            "shtamp_c0_brown",
            "shtamp_c1_white",
            "shtamp_c1_cream",
            "shtamp_c1_brown",
            "shtamp_c2_white",
            "shtamp_c2_cream",
            "shtamp_c2_brown",
            "shtamp_c3_white",
            "shtamp_c3_cream",
            "shtamp_c3_brown",
            "shtamp_dirt",
            "c0_box_size",
            "c1_box_size",
            "cB_white",
            "cB_cream",
            "cB_brown",
            "seller_cB_white_cost",
            "seller_cB_cream_cost",
            "seller_cB_brown_cost",
            "buyer_cB_white_cost",
            "buyer_cB_cream_cost",
            "buyer_cB_brown_cost",
            "c0_white",
            "c0_cream",
            "c0_brown",
            "seller_c0_white_cost",
            "seller_c0_cream_cost",
            "seller_c0_brown_cost",
            "buyer_c0_white_cost",
            "buyer_c0_cream_cost",
            "buyer_c0_brown_cost",
            "c1_white",
            "c1_cream",
            "c1_brown",
            "seller_c1_white_cost",
            "seller_c1_cream_cost",
            "seller_c1_brown_cost",
            "buyer_c1_white_cost",
            "buyer_c1_cream_cost",
            "buyer_c1_brown_cost",
            "c2_white",
            "c2_cream",
            "c2_brown",
            "seller_c2_white_cost",
            "seller_c2_cream_cost",
            "seller_c2_brown_cost",
            "buyer_c2_white_cost",
            "buyer_c2_cream_cost",
            "buyer_c2_brown_cost",
            "c3_white",
            "c3_cream",
            "c3_brown",
            "seller_c3_white_cost",
            "seller_c3_cream_cost",
            "seller_c3_brown_cost",
            "buyer_c3_white_cost",
            "buyer_c3_cream_cost",
            "buyer_c3_brown_cost",
            "cB_white_fermer",
            "cB_cream_fermer",
            "cB_brown_fermer",
            "c0_white_fermer",
            "c0_cream_fermer",
            "c0_brown_fermer",
            "c1_white_fermer",
            "c1_cream_fermer",
            "c1_brown_fermer",
            "dirt",
            "buyer_dirt_cost",
            "seller_dirt_cost",
            "dirt_nasechka",
            "buyer_dirt_nasechka_cost",
            "seller_dirt_nasechka_cost",
        ]


class ConfirmedCalculateEggsNameSerializer(serializers.ModelSerializer):
    delivery_date_from_seller = serializers.DateField(
        input_formats=["%d/%m/%Y", "%d.%m.%Y", "iso-8601"], required=False
    )
    delivery_date_to_buyer = serializers.DateField(
        input_formats=["%d/%m/%Y", "%d.%m.%Y", "iso-8601"], required=False
    )
    comment_detail = CommentEggWsSerializer(read_only=True, source="comment_json")
    owner_name = serializers.ReadOnlyField(source="owner_name_orm")
    buyer_name = serializers.ReadOnlyField(source="buyer_name_orm")
    seller_name = serializers.ReadOnlyField(source="seller_name_orm")
    seller_manager = serializers.ReadOnlyField(source="seller_manager_orm")
    app_seller_owner = serializers.ReadOnlyField(source="application_from_seller_orm")
    app_buyer_owner = serializers.ReadOnlyField(source="application_from_buyer_orm")
    buyer_manager = serializers.ReadOnlyField(source="buyer_manager_orm")
    sum_buyer = serializers.ReadOnlyField(source="sum_buyer_orm")
    sum_seller = serializers.ReadOnlyField(source="sum_seller_orm")
    expense_bonus = serializers.ReadOnlyField(source="expense_bonus_orm")
    expense_total = serializers.ReadOnlyField(source="expense_total_orm")
    expense_detail_json = serializers.ReadOnlyField(source="expense_detail_json_orm")
    logic_inn = serializers.ReadOnlyField(source="logic_inn_orm")
    logic_name = serializers.ReadOnlyField(source="logic_name_orm")
    expense_logic_pay = serializers.ReadOnlyField(source="expense_logic_pay_orm")
    expense_logic_name = serializers.ReadOnlyField(source="expense_logic_name_orm")
    sebes = serializers.ReadOnlyField(source="sebes_plus")
    rounded_margin = serializers.SerializerMethodField()

    def get_rounded_margin(self, instance):
        return "{:.2f}".format(instance.margin)

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        for i in EGGS_CATS:
            if instance.__dict__[i]:
                representation[i] = int(instance.__dict__[i]) / 10
        return representation

    class Meta:
        model = BaseDealEggsModel
        fields = [
            "id",
            "status",
            "comment",
            "note_calc",
            "note_conf_calc",
            "comment_json",
            "comment_detail",
            "application_from_buyer",
            "application_from_seller",
            "buyer",
            "seller",
            "owner",
            "entity",
            "current_logic",
            "additional_expense",
            "documents",
            "subtruct_delivery",
            "extra_manager_sell",
            "extra_manager_buy",
            "cash",
            "import_application",
            "calc_ready",
            "logic_confirmed",
            "is_active",
            "id_from_1c",
            "year_from_1c",
            "stock_deal",
            "delivery_cost",
            "delivery_by_seller",
            "delivery_by_buyer",
            "delivery_form_payment",
            "delivery_type_of_payment",
            "delivery_date_from_seller",
            "delivery_date_to_buyer",
            "loading_address",
            "unloading_address",
            "upd_incoming_1c",
            "upd_outgoing_1c",
            "logic_our_debt_for_app_contract",
            "logic_our_pay_amount",
            "postponement_pay_for_us",
            "postponement_pay_for_buyer",
            "margin",
            "rounded_margin",
            "shtamp_cB_white",
            "shtamp_cB_cream",
            "shtamp_cB_brown",
            "shtamp_c0_white",
            "shtamp_c0_cream",
            "shtamp_c0_brown",
            "shtamp_c1_white",
            "shtamp_c1_cream",
            "shtamp_c1_brown",
            "shtamp_c2_white",
            "shtamp_c2_cream",
            "shtamp_c2_brown",
            "shtamp_c3_white",
            "shtamp_c3_cream",
            "shtamp_c3_brown",
            "shtamp_dirt",
            "c0_box_size",
            "c1_box_size",
            "cB_white",
            "cB_cream",
            "cB_brown",
            "seller_cB_white_cost",
            "seller_cB_cream_cost",
            "seller_cB_brown_cost",
            "buyer_cB_white_cost",
            "buyer_cB_cream_cost",
            "buyer_cB_brown_cost",
            "c0_white",
            "c0_cream",
            "c0_brown",
            "seller_c0_white_cost",
            "seller_c0_cream_cost",
            "seller_c0_brown_cost",
            "buyer_c0_white_cost",
            "buyer_c0_cream_cost",
            "buyer_c0_brown_cost",
            "c1_white",
            "c1_cream",
            "c1_brown",
            "seller_c1_white_cost",
            "seller_c1_cream_cost",
            "seller_c1_brown_cost",
            "buyer_c1_white_cost",
            "buyer_c1_cream_cost",
            "buyer_c1_brown_cost",
            "c2_white",
            "c2_cream",
            "c2_brown",
            "seller_c2_white_cost",
            "seller_c2_cream_cost",
            "seller_c2_brown_cost",
            "buyer_c2_white_cost",
            "buyer_c2_cream_cost",
            "buyer_c2_brown_cost",
            "c3_white",
            "c3_cream",
            "c3_brown",
            "seller_c3_white_cost",
            "seller_c3_cream_cost",
            "seller_c3_brown_cost",
            "buyer_c3_white_cost",
            "buyer_c3_cream_cost",
            "buyer_c3_brown_cost",
            "cB_white_fermer",
            "cB_cream_fermer",
            "cB_brown_fermer",
            "c0_white_fermer",
            "c0_cream_fermer",
            "c0_brown_fermer",
            "c1_white_fermer",
            "c1_cream_fermer",
            "c1_brown_fermer",
            "dirt",
            "buyer_dirt_cost",
            "seller_dirt_cost",
            "dirt_nasechka",
            "buyer_dirt_nasechka_cost",
            "seller_dirt_nasechka_cost",
        ] + [
            "buyer_name",
            "seller_name",
            "owner_name",
            "logic_name",
            "logic_inn",
            "expense_total",
            "expense_detail_json",
            "seller_manager",
            "buyer_manager",
            "sum_buyer",
            "sum_seller",
            "expense_logic_pay",
            "expense_logic_name",
            "expense_bonus",
            "sebes",
            "app_buyer_owner",
            "app_seller_owner",
        ]


class ConfirmedCalculateEggsNameSerializerObserver(serializers.ModelSerializer):
    delivery_date_from_seller = serializers.DateField(
        input_formats=["%d/%m/%Y", "%d.%m.%Y", "iso-8601"], required=False
    )
    delivery_date_to_buyer = serializers.DateField(
        input_formats=["%d/%m/%Y", "%d.%m.%Y", "iso-8601"], required=False
    )
    comment_detail = CommentEggWsSerializer(read_only=True, source="comment_json")
    owner_name = serializers.SerializerMethodField()
    buyer_name = serializers.SerializerMethodField()
    seller_name = serializers.SerializerMethodField()
    expense_total = serializers.SerializerMethodField()
    expense_detail_json = serializers.SerializerMethodField()
    logic_name = serializers.SerializerMethodField()
    logic_inn = serializers.SerializerMethodField()
    seller_manager = serializers.SerializerMethodField()
    buyer_manager = serializers.SerializerMethodField()
    sum_seller = serializers.SerializerMethodField()
    sum_buyer = serializers.SerializerMethodField()
    expense_logic_pay = serializers.SerializerMethodField()
    expense_logic_name = serializers.SerializerMethodField()
    rounded_margin = serializers.SerializerMethodField()
    expense_bonus = serializers.SerializerMethodField()
    sebes = serializers.SerializerMethodField()
    app_seller_owner = serializers.SerializerMethodField()
    app_buyer_owner = serializers.SerializerMethodField()

    def get_app_seller_owner(self, instance):
        return instance.application_from_seller.owner.username

    def get_app_buyer_owner(self, instance):
        return instance.application_from_buyer.owner.username

    def get_sebes(self, instance):
        if instance.stock_deal:
            return calc_sebes(instance)
        else:
            return 0

    def get_expense_bonus(self, instance):
        return instance.additional_expense.bonus

    def get_rounded_margin(self, instance):
        return "{:.2f}".format(instance.margin)

    def get_expense_logic_pay(self, instance):
        return instance.additional_expense.logic_pay

    def get_expense_logic_name(self, instance):
        return instance.additional_expense.logic_name

    def get_seller_manager(self, instance):
        return instance.seller.manager.username

    def get_buyer_manager(self, instance):
        return instance.buyer.manager.username

    def get_expense_total(self, instance):
        return instance.additional_expense.expense_total

    def get_expense_detail_json(self, instance):
        return instance.additional_expense.expense_detail_json

    def get_owner_name(self, instance):
        return instance.owner.username

    def get_buyer_name(self, instance):
        return instance.buyer.requisites.name

    def get_seller_name(self, instance):
        return instance.seller.requisites.name

    def get_logic_name(self, instance):
        try:
            return instance.current_logic.requisites.name
        except AttributeError:
            return None

    def get_logic_inn(self, instance):
        try:
            return instance.current_logic.inn
        except AttributeError:
            return None

    def get_sum_seller(self, instance):
        return get_sum_seller(instance)

    def get_sum_buyer(self, instance):
        return get_sum_buyer(instance)

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        for i in EGGS_CATS:
            if instance.__dict__[i]:
                representation[i] = int(instance.__dict__[i]) / 10
        return representation

    class Meta:
        model = BaseDealEggsModel
        fields = [
            "id",
            "status",
            "comment",
            "note_calc",
            "note_conf_calc",
            "comment_json",
            "comment_detail",
            "application_from_buyer",
            "application_from_seller",
            "buyer",
            "seller",
            "owner",
            "entity",
            "subtruct_delivery",
            "current_logic",
            "additional_expense",
            "documents",
            "extra_manager_sell",
            "extra_manager_buy",
            "cash",
            "import_application",
            "calc_ready",
            "logic_confirmed",
            "is_active",
            "id_from_1c",
            "year_from_1c",
            "stock_deal",
            "delivery_cost",
            "delivery_by_seller",
            "delivery_by_buyer",
            "delivery_form_payment",
            "delivery_type_of_payment",
            "delivery_date_from_seller",
            "delivery_date_to_buyer",
            "loading_address",
            "unloading_address",
            "upd_incoming_1c",
            "upd_outgoing_1c",
            "logic_our_debt_for_app_contract",
            "logic_our_pay_amount",
            "postponement_pay_for_us",
            "postponement_pay_for_buyer",
            "margin",
            "rounded_margin",
            "shtamp_cB_white",
            "shtamp_cB_cream",
            "shtamp_cB_brown",
            "shtamp_c0_white",
            "shtamp_c0_cream",
            "shtamp_c0_brown",
            "shtamp_c1_white",
            "shtamp_c1_cream",
            "shtamp_c1_brown",
            "shtamp_c2_white",
            "shtamp_c2_cream",
            "shtamp_c2_brown",
            "shtamp_c3_white",
            "shtamp_c3_cream",
            "shtamp_c3_brown",
            "shtamp_dirt",
            "c0_box_size",
            "c1_box_size",
            "cB_white",
            "cB_cream",
            "cB_brown",
            "seller_cB_white_cost",
            "seller_cB_cream_cost",
            "seller_cB_brown_cost",
            "buyer_cB_white_cost",
            "buyer_cB_cream_cost",
            "buyer_cB_brown_cost",
            "c0_white",
            "c0_cream",
            "c0_brown",
            "seller_c0_white_cost",
            "seller_c0_cream_cost",
            "seller_c0_brown_cost",
            "buyer_c0_white_cost",
            "buyer_c0_cream_cost",
            "buyer_c0_brown_cost",
            "c1_white",
            "c1_cream",
            "c1_brown",
            "seller_c1_white_cost",
            "seller_c1_cream_cost",
            "seller_c1_brown_cost",
            "buyer_c1_white_cost",
            "buyer_c1_cream_cost",
            "buyer_c1_brown_cost",
            "c2_white",
            "c2_cream",
            "c2_brown",
            "seller_c2_white_cost",
            "seller_c2_cream_cost",
            "seller_c2_brown_cost",
            "buyer_c2_white_cost",
            "buyer_c2_cream_cost",
            "buyer_c2_brown_cost",
            "c3_white",
            "c3_cream",
            "c3_brown",
            "seller_c3_white_cost",
            "seller_c3_cream_cost",
            "seller_c3_brown_cost",
            "buyer_c3_white_cost",
            "buyer_c3_cream_cost",
            "buyer_c3_brown_cost",
            "cB_white_fermer",
            "cB_cream_fermer",
            "cB_brown_fermer",
            "c0_white_fermer",
            "c0_cream_fermer",
            "c0_brown_fermer",
            "c1_white_fermer",
            "c1_cream_fermer",
            "c1_brown_fermer",
            "dirt",
            "buyer_dirt_cost",
            "seller_dirt_cost",
            "dirt_nasechka",
            "buyer_dirt_nasechka_cost",
            "seller_dirt_nasechka_cost",
        ] + [
            "buyer_name",
            "seller_name",
            "owner_name",
            "logic_name",
            "logic_inn",
            "expense_total",
            "expense_detail_json",
            "seller_manager",
            "buyer_manager",
            "sum_buyer",
            "sum_seller",
            "expense_logic_name",
            "expense_logic_pay",
            "expense_bonus",
            "sebes",
            "app_buyer_owner",
            "app_seller_owner",
        ]


class BaseDealEggsSerializerStat(serializers.ModelSerializer):
    buyer_name = serializers.SerializerMethodField()
    seller_name = serializers.SerializerMethodField()
    money_amount = serializers.ReadOnlyField(source="grisha_loh")

    def get_buyer_name(self, instance):
        return instance.buyer.requisites.name

    def get_seller_name(self, instance):
        return instance.seller.requisites.name

    class Meta:
        model = BaseDealEggsModel
        fields = [
            "id",
            "seller_name",
            "buyer_name",
            "deal_our_pay_amount",
            "deal_buyer_pay_amount",
            "money_amount",
        ]


class BaseDealEggsSerializer(serializers.ModelSerializer):
    delivery_date_from_seller = serializers.DateField(
        input_formats=["%d/%m/%Y", "%d.%m.%Y", "iso-8601"], required=False
    )
    delivery_date_to_buyer = serializers.DateField(
        input_formats=["%d/%m/%Y", "%d.%m.%Y", "iso-8601"], required=False
    )
    actual_loading_date = serializers.DateField(
        input_formats=["%d/%m/%Y", "%d.%m.%Y", "iso-8601"], required=False
    )
    actual_unloading_date = serializers.DateField(
        input_formats=["%d/%m/%Y", "%d.%m.%Y", "iso-8601"], required=False
    )
    sum_seller = serializers.SerializerMethodField()
    sum_buyer = serializers.SerializerMethodField()
    rounded_margin = serializers.SerializerMethodField()

    def get_rounded_margin(self, instance):
        return "{:.2f}".format(instance.margin)

    def get_sum_seller(self, instance):
        return get_sum_seller(instance)

    def get_sum_buyer(self, instance):
        return get_sum_buyer(instance)

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        for i in EGGS_CATS:
            if instance.__dict__[i]:
                representation[i] = int(instance.__dict__[i]) / 10
        return representation

    class Meta:
        model = BaseDealEggsModel
        fields = [
            "id",
            "status",
            "comment",
            "note_calc",
            "note_conf_calc",
            "deal_status",
            "application_from_buyer",
            "application_from_seller",
            "buyer",
            "seller",
            "owner",
            "entity",
            "current_logic",
            "additional_expense",
            "documents",
            "extra_manager_sell",
            "extra_manager_buy",
            "cash",
            "subtruct_delivery",
            "import_application",
            "calc_ready",
            "logic_confirmed",
            "deal_status_ready_to_change",
            "id_from_1c",
            "year_from_1c",
            "deal_manager",
            "deal_director",
            "stock_deal",
            "deal_status_multi_int",
            "delivery_cost",
            "delivery_by_seller",
            "delivery_by_buyer",
            "delivery_form_payment",
            "delivery_type_of_payment",
            "delivery_date_from_seller",
            "delivery_date_to_buyer",
            "loading_address",
            "unloading_address",
            "actual_loading_date",
            "actual_unloading_date",
            "upd_incoming_1c",
            "upd_outgoing_1c",
            "logic_our_debt_for_app_contract",
            "logic_our_pay_amount",
            "logic_our_debt_UPD",
            "payback_day_for_us_logic",
            "postponement_pay_for_us",
            "postponement_pay_for_buyer",
            "margin",
            "payback_day_for_us",
            "payback_day_for_buyer",
            "deal_our_pay_amount",
            "deal_buyer_pay_amount",
            "deal_our_debt_UPD",
            "deal_buyer_debt_UPD",
            "rounded_margin",
            "shtamp_cB_white",
            "shtamp_cB_cream",
            "shtamp_cB_brown",
            "shtamp_c0_white",
            "shtamp_c0_cream",
            "shtamp_c0_brown",
            "shtamp_c1_white",
            "shtamp_c1_cream",
            "shtamp_c1_brown",
            "shtamp_c2_white",
            "shtamp_c2_cream",
            "shtamp_c2_brown",
            "shtamp_c3_white",
            "shtamp_c3_cream",
            "shtamp_c3_brown",
            "shtamp_dirt",
            "c0_box_size",
            "c1_box_size",
            "cB_white",
            "cB_cream",
            "cB_brown",
            "seller_cB_white_cost",
            "seller_cB_cream_cost",
            "seller_cB_brown_cost",
            "buyer_cB_white_cost",
            "buyer_cB_cream_cost",
            "buyer_cB_brown_cost",
            "c0_white",
            "c0_cream",
            "c0_brown",
            "seller_c0_white_cost",
            "seller_c0_cream_cost",
            "seller_c0_brown_cost",
            "buyer_c0_white_cost",
            "buyer_c0_cream_cost",
            "buyer_c0_brown_cost",
            "c1_white",
            "c1_cream",
            "c1_brown",
            "seller_c1_white_cost",
            "seller_c1_cream_cost",
            "seller_c1_brown_cost",
            "buyer_c1_white_cost",
            "buyer_c1_cream_cost",
            "buyer_c1_brown_cost",
            "c2_white",
            "c2_cream",
            "c2_brown",
            "seller_c2_white_cost",
            "seller_c2_cream_cost",
            "seller_c2_brown_cost",
            "buyer_c2_white_cost",
            "buyer_c2_cream_cost",
            "buyer_c2_brown_cost",
            "c3_white",
            "c3_cream",
            "c3_brown",
            "seller_c3_white_cost",
            "seller_c3_cream_cost",
            "seller_c3_brown_cost",
            "buyer_c3_white_cost",
            "buyer_c3_cream_cost",
            "buyer_c3_brown_cost",
            "cB_white_fermer",
            "cB_cream_fermer",
            "cB_brown_fermer",
            "c0_white_fermer",
            "c0_cream_fermer",
            "c0_brown_fermer",
            "c1_white_fermer",
            "c1_cream_fermer",
            "c1_brown_fermer",
            "dirt",
            "buyer_dirt_cost",
            "seller_dirt_cost",
            "dirt_nasechka",
            "buyer_dirt_nasechka_cost",
            "seller_dirt_nasechka_cost",
        ] + [
            "sum_buyer",
            "sum_seller",
        ]


class BaseDealEggsWsSerializer(serializers.ModelSerializer):
    sum_seller = serializers.SerializerMethodField()
    sum_buyer = serializers.SerializerMethodField()

    def get_sum_seller(self, instance):
        return get_sum_seller(instance)

    def get_sum_buyer(self, instance):
        return get_sum_buyer(instance)

    class Meta:
        model = BaseDealEggsModel
        fields = [
            "id",
            "status",
            "deal_status",
            "entity",
            "additional_expense",
            "documents",
            "cash",
            "import_application",
            "deal_status_ready_to_change",
            "id_from_1c",
            "year_from_1c",
            "deal_manager",
            "subtruct_delivery",
            "delivery_form_payment",
            "delivery_type_of_payment",
            "delivery_date_from_seller",
            "delivery_date_to_buyer",
            "logic_our_debt_for_app_contract",
            "logic_our_pay_amount",
            "logic_our_debt_UPD",
            "payback_day_for_us_logic",
            "postponement_pay_for_us",
            "postponement_pay_for_buyer",
            "payback_day_for_us",
            "payback_day_for_buyer",
            "deal_our_pay_amount",
            "deal_buyer_pay_amount",
            "deal_our_debt_UPD",
            "deal_buyer_debt_UPD",
        ] + [
            "sum_buyer",
            "sum_seller",
        ]


class BaseDealEggsNameSerializer(serializers.ModelSerializer):
    documents_detail = DocumentsDealGetEggsSerializer(
        read_only=True, source="documents"
    )
    comment_detail = CommentEggWsSerializer(read_only=True, source="comment_json")
    owner_name = serializers.ReadOnlyField(source="owner_name_orm")
    buyer_name = serializers.ReadOnlyField(source="buyer_name_orm")
    seller_name = serializers.ReadOnlyField(source="seller_name_orm")
    seller_manager = serializers.ReadOnlyField(source="seller_manager_orm")
    buyer_manager = serializers.ReadOnlyField(source="buyer_manager_orm")
    app_seller_owner = serializers.ReadOnlyField(source="application_from_seller_orm")
    app_buyer_owner = serializers.ReadOnlyField(source="application_from_buyer_orm")
    sum_buyer = serializers.ReadOnlyField(source="sum_buyer_orm")
    sum_seller = serializers.ReadOnlyField(source="sum_seller_orm")
    expense_total = serializers.ReadOnlyField(source="expense_total_orm")
    expense_detail_json = serializers.ReadOnlyField(source="expense_detail_json_orm")
    logic_inn = serializers.ReadOnlyField(source="logic_inn_orm")
    logic_name = serializers.ReadOnlyField(source="logic_name_orm")
    expense_logic_pay = serializers.ReadOnlyField(source="expense_logic_pay_orm")
    expense_bonus = serializers.ReadOnlyField(source="expense_bonus_orm")
    expense_logic_name = serializers.ReadOnlyField(source="expense_logic_name_orm")
    payment_logic_percent = serializers.ReadOnlyField(
        source="payment_logic_percent_orm"
    )
    sebes = serializers.ReadOnlyField(source="sebes_plus")
    mailing_status = serializers.ReadOnlyField(source="mailing_status_orm")
    overdue_days_buyer = serializers.SerializerMethodField()
    rounded_margin = serializers.SerializerMethodField()

    def get_overdue_days_buyer(self, obj):
        # Проверяем наличие атрибута
        return getattr(obj, "overdue_days_buyer", 0)

    def get_rounded_margin(self, instance):
        return "{:.2f}".format(instance.margin)

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        for i in EGGS_CATS:
            if instance.__dict__[i]:
                representation[i] = int(instance.__dict__[i]) / 10
        return representation

    class Meta:
        model = BaseDealEggsModel
        fields = [
            "id",
            "status",
            "comment",
            "note_calc",
            "note_conf_calc",
            "deal_status",
            "comment_json",
            "comment_detail",
            "application_from_buyer",
            "application_from_seller",
            "buyer",
            "seller",
            "owner",
            "entity",
            "current_logic",
            "additional_expense",
            "documents",
            "extra_manager_sell",
            "extra_manager_buy",
            "cash",
            "subtruct_delivery",
            "import_application",
            "calc_ready",
            "logic_confirmed",
            "is_active",
            "id_from_1c",
            "year_from_1c",
            "stock_deal",
            "deal_status_multi_int",
            "delivery_cost",
            "delivery_by_seller",
            "delivery_by_buyer",
            "delivery_form_payment",
            "delivery_type_of_payment",
            "delivery_date_from_seller",
            "delivery_date_to_buyer",
            "loading_address",
            "unloading_address",
            "actual_loading_date",
            "actual_unloading_date",
            "upd_incoming_1c",
            "upd_outgoing_1c",
            "logic_our_debt_for_app_contract",
            "logic_our_pay_amount",
            "logic_our_debt_UPD",
            "payback_day_for_us_logic",
            "postponement_pay_for_us",
            "postponement_pay_for_buyer",
            "margin",
            "rounded_margin",
            "payback_day_for_us",
            "payback_day_for_buyer",
            "deal_our_debt_UPD",
            "deal_buyer_debt_UPD",
            "deal_buyer_pay_amount",
            "deal_our_pay_amount",
            "shtamp_cB_white",
            "shtamp_cB_cream",
            "shtamp_cB_brown",
            "shtamp_c0_white",
            "shtamp_c0_cream",
            "shtamp_c0_brown",
            "shtamp_c1_white",
            "shtamp_c1_cream",
            "shtamp_c1_brown",
            "shtamp_c2_white",
            "shtamp_c2_cream",
            "shtamp_c2_brown",
            "shtamp_c3_white",
            "shtamp_c3_cream",
            "shtamp_c3_brown",
            "shtamp_dirt",
            "c0_box_size",
            "c1_box_size",
            "cB_white",
            "cB_cream",
            "cB_brown",
            "seller_cB_white_cost",
            "seller_cB_cream_cost",
            "seller_cB_brown_cost",
            "buyer_cB_white_cost",
            "buyer_cB_cream_cost",
            "buyer_cB_brown_cost",
            "c0_white",
            "c0_cream",
            "c0_brown",
            "seller_c0_white_cost",
            "seller_c0_cream_cost",
            "seller_c0_brown_cost",
            "buyer_c0_white_cost",
            "buyer_c0_cream_cost",
            "buyer_c0_brown_cost",
            "c1_white",
            "c1_cream",
            "c1_brown",
            "seller_c1_white_cost",
            "seller_c1_cream_cost",
            "seller_c1_brown_cost",
            "buyer_c1_white_cost",
            "buyer_c1_cream_cost",
            "buyer_c1_brown_cost",
            "c2_white",
            "c2_cream",
            "c2_brown",
            "seller_c2_white_cost",
            "seller_c2_cream_cost",
            "seller_c2_brown_cost",
            "buyer_c2_white_cost",
            "buyer_c2_cream_cost",
            "buyer_c2_brown_cost",
            "c3_white",
            "c3_cream",
            "c3_brown",
            "seller_c3_white_cost",
            "seller_c3_cream_cost",
            "seller_c3_brown_cost",
            "buyer_c3_white_cost",
            "buyer_c3_cream_cost",
            "buyer_c3_brown_cost",
            "cB_white_fermer",
            "cB_cream_fermer",
            "cB_brown_fermer",
            "c0_white_fermer",
            "c0_cream_fermer",
            "c0_brown_fermer",
            "c1_white_fermer",
            "c1_cream_fermer",
            "c1_brown_fermer",
            "dirt",
            "buyer_dirt_cost",
            "seller_dirt_cost",
            "dirt_nasechka",
            "buyer_dirt_nasechka_cost",
            "seller_dirt_nasechka_cost",
        ] + [
            "buyer_name",
            "seller_name",
            "owner_name",
            "logic_name",
            "logic_inn",
            "expense_total",
            "expense_detail_json",
            "documents_detail",
            "seller_manager",
            "buyer_manager",
            "sum_seller",
            "sum_buyer",
            "expense_logic_name",
            "expense_logic_pay",
            "payment_logic_percent",
            "sebes",
            "expense_bonus",
            "app_buyer_owner",
            "app_seller_owner",
            "overdue_days_buyer",
            "mailing_status",
        ]


class BaseDealEggsNameSerializerObserver(serializers.ModelSerializer):
    documents_detail = DocumentsDealGetEggsSerializer(
        read_only=True, source="documents"
    )
    comment_detail = CommentEggWsSerializer(read_only=True, source="comment_json")
    owner_name = serializers.SerializerMethodField()
    buyer_name = serializers.SerializerMethodField()
    seller_name = serializers.SerializerMethodField()
    expense_total = serializers.SerializerMethodField()
    expense_detail_json = serializers.SerializerMethodField()
    logic_name = serializers.SerializerMethodField()
    logic_inn = serializers.SerializerMethodField()
    seller_manager = serializers.SerializerMethodField()
    buyer_manager = serializers.SerializerMethodField()
    sum_seller = serializers.SerializerMethodField()
    sum_buyer = serializers.SerializerMethodField()
    expense_logic_pay = serializers.SerializerMethodField()
    expense_logic_name = serializers.SerializerMethodField()
    rounded_margin = serializers.SerializerMethodField()
    payment_logic_percent = serializers.SerializerMethodField()
    expense_bonus = serializers.SerializerMethodField()
    sebes = serializers.SerializerMethodField()
    app_seller_owner = serializers.SerializerMethodField()
    app_buyer_owner = serializers.SerializerMethodField()

    def get_app_seller_owner(self, instance):
        return instance.application_from_seller.owner.username

    def get_app_buyer_owner(self, instance):
        return instance.application_from_buyer.owner.username

    def get_sebes(self, instance):
        if instance.stock_deal:
            return calc_sebes(instance)
        else:
            return 0

    def get_expense_bonus(self, instance):
        return instance.additional_expense.bonus

    def get_rounded_margin(self, instance):
        return "{:.2f}".format(instance.margin)

    def get_expense_logic_pay(self, instance):
        return instance.additional_expense.logic_pay

    def get_expense_logic_name(self, instance):
        return instance.additional_expense.logic_name

    def get_seller_manager(self, instance):
        return instance.seller.manager.username

    def get_buyer_manager(self, instance):
        return instance.buyer.manager.username

    def get_expense_total(self, instance):
        return instance.additional_expense.expense_total

    def get_expense_detail_json(self, instance):
        return instance.additional_expense.expense_detail_json

    def get_owner_name(self, instance):
        return instance.owner.username

    def get_buyer_name(self, instance):
        return instance.buyer.requisites.name

    def get_seller_name(self, instance):
        return instance.seller.requisites.name

    def get_logic_name(self, instance):
        return instance.current_logic.requisites.name

    def get_logic_inn(self, instance):
        return instance.current_logic.inn

    def get_sum_seller(self, instance):
        return get_sum_seller(instance)

    def get_sum_buyer(self, instance):
        return get_sum_buyer(instance)

    def get_payment_logic_percent(self, instance) -> float | None:
        if instance.delivery_by_buyer or instance.delivery_by_seller:
            return None
        else:
            if instance.logic_our_debt_UPD:
                one_percent = instance.logic_our_debt_UPD / 100
                return (
                    instance.logic_our_debt_UPD + instance.logic_our_pay_amount
                ) / one_percent
            elif (
                instance.logic_our_debt_for_app_contract
                and instance.logic_our_debt_UPD == 0
            ):
                one_percent = instance.logic_our_debt_for_app_contract / 100
                return (
                    instance.logic_our_debt_for_app_contract
                    + instance.logic_our_pay_amount
                ) / one_percent
            else:
                pass
                # raise custom_error('error in get_payment_logic_percent in logic statistic data', 433)

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        for i in EGGS_CATS:
            if instance.__dict__[i]:
                representation[i] = int(instance.__dict__[i]) / 10
        return representation

    class Meta:
        model = BaseDealEggsModel
        fields = [
            "id",
            "status",
            "comment",
            "note_calc",
            "note_conf_calc",
            "deal_status",
            "comment_json",
            "comment_detail",
            "application_from_buyer",
            "application_from_seller",
            "subtruct_delivery",
            "buyer",
            "seller",
            "owner",
            "entity",
            "current_logic",
            "additional_expense",
            "documents",
            "extra_manager_sell",
            "extra_manager_buy",
            "cash",
            "import_application",
            "calc_ready",
            "logic_confirmed",
            "is_active",
            "id_from_1c",
            "year_from_1c",
            "stock_deal",
            "deal_status_multi_int",
            "delivery_cost",
            "delivery_by_seller",
            "delivery_by_buyer",
            "delivery_form_payment",
            "delivery_type_of_payment",
            "delivery_date_from_seller",
            "delivery_date_to_buyer",
            "loading_address",
            "unloading_address",
            "actual_loading_date",
            "actual_unloading_date",
            "upd_incoming_1c",
            "upd_outgoing_1c",
            "logic_our_debt_for_app_contract",
            "logic_our_pay_amount",
            "logic_our_debt_UPD",
            "payback_day_for_us_logic",
            "postponement_pay_for_us",
            "postponement_pay_for_buyer",
            "margin",
            "rounded_margin",
            "payback_day_for_us",
            "payback_day_for_buyer",
            "deal_our_debt_UPD",
            "deal_buyer_debt_UPD",
            "deal_buyer_pay_amount",
            "deal_our_pay_amount",
            "shtamp_cB_white",
            "shtamp_cB_cream",
            "shtamp_cB_brown",
            "shtamp_c0_white",
            "shtamp_c0_cream",
            "shtamp_c0_brown",
            "shtamp_c1_white",
            "shtamp_c1_cream",
            "shtamp_c1_brown",
            "shtamp_c2_white",
            "shtamp_c2_cream",
            "shtamp_c2_brown",
            "shtamp_c3_white",
            "shtamp_c3_cream",
            "shtamp_c3_brown",
            "shtamp_dirt",
            "c0_box_size",
            "c1_box_size",
            "cB_white",
            "cB_cream",
            "cB_brown",
            "seller_cB_white_cost",
            "seller_cB_cream_cost",
            "seller_cB_brown_cost",
            "buyer_cB_white_cost",
            "buyer_cB_cream_cost",
            "buyer_cB_brown_cost",
            "c0_white",
            "c0_cream",
            "c0_brown",
            "seller_c0_white_cost",
            "seller_c0_cream_cost",
            "seller_c0_brown_cost",
            "buyer_c0_white_cost",
            "buyer_c0_cream_cost",
            "buyer_c0_brown_cost",
            "c1_white",
            "c1_cream",
            "c1_brown",
            "seller_c1_white_cost",
            "seller_c1_cream_cost",
            "seller_c1_brown_cost",
            "buyer_c1_white_cost",
            "buyer_c1_cream_cost",
            "buyer_c1_brown_cost",
            "c2_white",
            "c2_cream",
            "c2_brown",
            "seller_c2_white_cost",
            "seller_c2_cream_cost",
            "seller_c2_brown_cost",
            "buyer_c2_white_cost",
            "buyer_c2_cream_cost",
            "buyer_c2_brown_cost",
            "c3_white",
            "c3_cream",
            "c3_brown",
            "seller_c3_white_cost",
            "seller_c3_cream_cost",
            "seller_c3_brown_cost",
            "buyer_c3_white_cost",
            "buyer_c3_cream_cost",
            "buyer_c3_brown_cost",
            "cB_white_fermer",
            "cB_cream_fermer",
            "cB_brown_fermer",
            "c0_white_fermer",
            "c0_cream_fermer",
            "c0_brown_fermer",
            "c1_white_fermer",
            "c1_cream_fermer",
            "c1_brown_fermer",
            "dirt",
            "buyer_dirt_cost",
            "seller_dirt_cost",
            "dirt_nasechka",
            "buyer_dirt_nasechka_cost",
            "seller_dirt_nasechka_cost",
        ] + [
            "buyer_name",
            "seller_name",
            "owner_name",
            "logic_name",
            "logic_inn",
            "expense_total",
            "expense_detail_json",
            "documents_detail",
            "seller_manager",
            "buyer_manager",
            "sum_seller",
            "sum_buyer",
            "expense_logic_pay",
            "expense_logic_name",
            "payment_logic_percent",
            "expense_bonus",
            "sebes",
            "app_buyer_owner",
            "app_seller_owner",
        ]


class CompleteDealEggsModelSerializer(serializers.ModelSerializer):
    def to_representation(self, instance):
        representation = super().to_representation(instance)
        for i in EGGS_CATS:
            if instance.__dict__[i]:
                representation[i] = int(instance.__dict__[i]) / 10
        return representation

    class Meta:
        model = BaseDealEggsModel
        fields = [
            "id",
            "status",
            "comment",
            "note_calc",
            "note_conf_calc",
            "deal_status",
            "is_active",
            "application_from_buyer",
            "application_from_seller",
            "subtruct_delivery",
            "buyer",
            "seller",
            "owner",
            "entity",
            "current_logic",
            "additional_expense",
            "documents",
            "extra_manager_sell",
            "extra_manager_buy",
            "cash",
            "import_application",
            "calc_ready",
            "logic_confirmed",
            "deal_status_ready_to_change",
            "id_from_1c",
            "year_from_1c",
            "stock_deal",
            "delivery_cost",
            "delivery_by_seller",
            "delivery_by_buyer",
            "delivery_form_payment",
            "delivery_type_of_payment",
            "delivery_date_from_seller",
            "delivery_date_to_buyer",
            "loading_address",
            "unloading_address",
            "actual_loading_date",
            "actual_unloading_date",
            "upd_incoming_1c",
            "upd_outgoing_1c",
            "logic_our_debt_for_app_contract",
            "logic_our_pay_amount",
            "logic_our_debt_UPD",
            "payback_day_for_us_logic",
            "postponement_pay_for_us",
            "postponement_pay_for_buyer",
            "margin",
            "rounded_margin",
            "payback_day_for_us",
            "payback_day_for_buyer",
            "deal_our_pay_amount",
            "deal_buyer_pay_amount",
            "deal_our_debt_UPD",
            "deal_buyer_debt_UPD",
            "shtamp_cB_white",
            "shtamp_cB_cream",
            "shtamp_cB_brown",
            "shtamp_c0_white",
            "shtamp_c0_cream",
            "shtamp_c0_brown",
            "shtamp_c1_white",
            "shtamp_c1_cream",
            "shtamp_c1_brown",
            "shtamp_c2_white",
            "shtamp_c2_cream",
            "shtamp_c2_brown",
            "shtamp_c3_white",
            "shtamp_c3_cream",
            "shtamp_c3_brown",
            "shtamp_dirt",
            "c0_box_size",
            "c1_box_size",
            "cB_white",
            "cB_cream",
            "cB_brown",
            "seller_cB_white_cost",
            "seller_cB_cream_cost",
            "seller_cB_brown_cost",
            "buyer_cB_white_cost",
            "buyer_cB_cream_cost",
            "buyer_cB_brown_cost",
            "c0_white",
            "c0_cream",
            "c0_brown",
            "seller_c0_white_cost",
            "seller_c0_cream_cost",
            "seller_c0_brown_cost",
            "buyer_c0_white_cost",
            "buyer_c0_cream_cost",
            "buyer_c0_brown_cost",
            "c1_white",
            "c1_cream",
            "c1_brown",
            "seller_c1_white_cost",
            "seller_c1_cream_cost",
            "seller_c1_brown_cost",
            "buyer_c1_white_cost",
            "buyer_c1_cream_cost",
            "buyer_c1_brown_cost",
            "c2_white",
            "c2_cream",
            "c2_brown",
            "seller_c2_white_cost",
            "seller_c2_cream_cost",
            "seller_c2_brown_cost",
            "buyer_c2_white_cost",
            "buyer_c2_cream_cost",
            "buyer_c2_brown_cost",
            "c3_white",
            "c3_cream",
            "c3_brown",
            "seller_c3_white_cost",
            "seller_c3_cream_cost",
            "seller_c3_brown_cost",
            "buyer_c3_white_cost",
            "buyer_c3_cream_cost",
            "buyer_c3_brown_cost",
            "cB_white_fermer",
            "cB_cream_fermer",
            "cB_brown_fermer",
            "c0_white_fermer",
            "c0_cream_fermer",
            "c0_brown_fermer",
            "c1_white_fermer",
            "c1_cream_fermer",
            "c1_brown_fermer",
            "dirt",
            "buyer_dirt_cost",
            "seller_dirt_cost",
            "dirt_nasechka",
            "buyer_dirt_nasechka_cost",
            "seller_dirt_nasechka_cost",
        ]


class BaseCompDealEggsNameSerializer(serializers.ModelSerializer):  # TODO
    documents_detail = DocumentsDealGetEggsSerializer(
        read_only=True, source="documents"
    )
    comment_detail = CommentEggWsSerializer(read_only=True, source="comment_json")
    owner_name = serializers.ReadOnlyField(source="owner_name_orm")
    buyer_name = serializers.ReadOnlyField(source="buyer_name_orm")
    seller_name = serializers.ReadOnlyField(source="seller_name_orm")
    seller_manager = serializers.ReadOnlyField(source="seller_manager_orm")
    buyer_manager = serializers.ReadOnlyField(source="buyer_manager_orm")
    app_seller_owner = serializers.ReadOnlyField(source="application_from_seller_orm")
    app_buyer_owner = serializers.ReadOnlyField(source="application_from_buyer_orm")
    sum_buyer = serializers.ReadOnlyField(source="sum_buyer_orm")
    sum_seller = serializers.ReadOnlyField(source="sum_seller_orm")
    expense_bonus = serializers.ReadOnlyField(source="expense_bonus_orm")
    expense_total = serializers.ReadOnlyField(source="expense_total_orm")
    expense_detail_json = serializers.ReadOnlyField(source="expense_detail_json_orm")
    logic_inn = serializers.ReadOnlyField(source="logic_inn_orm")
    logic_name = serializers.ReadOnlyField(source="logic_name_orm")
    expense_logic_pay = serializers.ReadOnlyField(source="expense_logic_pay_orm")
    expense_logic_name = serializers.ReadOnlyField(source="expense_logic_name_orm")
    payment_logic_percent = serializers.ReadOnlyField(
        source="payment_logic_percent_orm"
    )
    sebes = serializers.ReadOnlyField(source="sebes_plus")
    rounded_margin = serializers.SerializerMethodField()

    def get_rounded_margin(self, instance):
        return "{:.2f}".format(instance.margin)

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        for i in EGGS_CATS:
            if instance.__dict__[i]:
                representation[i] = int(instance.__dict__[i]) / 10
        return representation

    class Meta:
        model = BaseDealEggsModel
        fields = [
            "id",
            "status",
            "comment",
            "note_calc",
            "note_conf_calc",
            "deal_status",
            "is_active",
            "subtruct_delivery",
            "comment_json",
            "comment_detail",
            # 'log_status_calc_query', 'log_status_conf_calc_query',
            # 'log_status_deal_query',
            "is_active",
            "id_from_1c",
            "year_from_1c",
            "stock_deal",
            "application_from_buyer",
            "application_from_seller",
            "buyer",
            "seller",
            "owner",
            "entity",
            "current_logic",
            "additional_expense",
            "documents",
            "extra_manager_sell",
            "extra_manager_buy",
            "cash",
            "import_application",
            "calc_ready",
            "logic_confirmed",
            "deal_status_ready_to_change",
            "delivery_cost",
            "delivery_by_seller",
            "delivery_by_buyer",
            "delivery_form_payment",
            "delivery_type_of_payment",
            "delivery_date_from_seller",
            "delivery_date_to_buyer",
            "loading_address",
            "unloading_address",
            "actual_loading_date",
            "actual_unloading_date",
            "upd_incoming_1c",
            "upd_outgoing_1c",
            "logic_our_debt_for_app_contract",
            "logic_our_pay_amount",
            "logic_our_debt_UPD",
            "payback_day_for_us_logic",
            "postponement_pay_for_us",
            "postponement_pay_for_buyer",
            "margin",
            "rounded_margin",
            "payback_day_for_us",
            "payback_day_for_buyer",
            "deal_our_pay_amount",
            "deal_buyer_pay_amount",
            "deal_our_debt_UPD",
            "deal_buyer_debt_UPD",
            "shtamp_cB_white",
            "shtamp_cB_cream",
            "shtamp_cB_brown",
            "shtamp_c0_white",
            "shtamp_c0_cream",
            "shtamp_c0_brown",
            "shtamp_c1_white",
            "shtamp_c1_cream",
            "shtamp_c1_brown",
            "shtamp_c2_white",
            "shtamp_c2_cream",
            "shtamp_c2_brown",
            "shtamp_c3_white",
            "shtamp_c3_cream",
            "shtamp_c3_brown",
            "shtamp_dirt",
            "c0_box_size",
            "c1_box_size",
            "cB_white",
            "cB_cream",
            "cB_brown",
            "seller_cB_white_cost",
            "seller_cB_cream_cost",
            "seller_cB_brown_cost",
            "buyer_cB_white_cost",
            "buyer_cB_cream_cost",
            "buyer_cB_brown_cost",
            "c0_white",
            "c0_cream",
            "c0_brown",
            "seller_c0_white_cost",
            "seller_c0_cream_cost",
            "seller_c0_brown_cost",
            "buyer_c0_white_cost",
            "buyer_c0_cream_cost",
            "buyer_c0_brown_cost",
            "c1_white",
            "c1_cream",
            "c1_brown",
            "seller_c1_white_cost",
            "seller_c1_cream_cost",
            "seller_c1_brown_cost",
            "buyer_c1_white_cost",
            "buyer_c1_cream_cost",
            "buyer_c1_brown_cost",
            "c2_white",
            "c2_cream",
            "c2_brown",
            "seller_c2_white_cost",
            "seller_c2_cream_cost",
            "seller_c2_brown_cost",
            "buyer_c2_white_cost",
            "buyer_c2_cream_cost",
            "buyer_c2_brown_cost",
            "c3_white",
            "c3_cream",
            "c3_brown",
            "seller_c3_white_cost",
            "seller_c3_cream_cost",
            "seller_c3_brown_cost",
            "buyer_c3_white_cost",
            "buyer_c3_cream_cost",
            "buyer_c3_brown_cost",
            "cB_white_fermer",
            "cB_cream_fermer",
            "cB_brown_fermer",
            "c0_white_fermer",
            "c0_cream_fermer",
            "c0_brown_fermer",
            "c1_white_fermer",
            "c1_cream_fermer",
            "c1_brown_fermer",
            "dirt",
            "buyer_dirt_cost",
            "seller_dirt_cost",
            "dirt_nasechka",
            "buyer_dirt_nasechka_cost",
            "seller_dirt_nasechka_cost",
        ] + [
            "buyer_name",
            "seller_name",
            "owner_name",
            "logic_name",
            "logic_inn",
            "expense_total",
            "expense_detail_json",
            "documents_detail",
            "seller_manager",
            "buyer_manager",
            "sum_buyer",
            "sum_seller",
            "expense_logic_pay",
            "expense_logic_name",
            "payment_logic_percent",
            "expense_bonus",
            "sebes",
            "app_buyer_owner",
            "app_seller_owner",
        ]


class BaseCompDealEggsNameSerializerObserver(serializers.ModelSerializer):
    documents_detail = DocumentsDealGetEggsSerializer(
        read_only=True, source="documents"
    )
    comment_detail = CommentEggWsSerializer(read_only=True, source="comment_json")
    owner_name = serializers.SerializerMethodField()
    buyer_name = serializers.SerializerMethodField()
    seller_name = serializers.SerializerMethodField()
    expense_total = serializers.SerializerMethodField()
    expense_detail_json = serializers.SerializerMethodField()
    logic_name = serializers.SerializerMethodField()
    logic_inn = serializers.SerializerMethodField()
    seller_manager = serializers.SerializerMethodField()
    buyer_manager = serializers.SerializerMethodField()
    sum_seller = serializers.SerializerMethodField()
    sum_buyer = serializers.SerializerMethodField()
    expense_logic_pay = serializers.SerializerMethodField()
    expense_logic_name = serializers.SerializerMethodField()
    rounded_margin = serializers.SerializerMethodField()
    expense_bonus = serializers.SerializerMethodField()
    sebes = serializers.SerializerMethodField()
    app_seller_owner = serializers.SerializerMethodField()
    app_buyer_owner = serializers.SerializerMethodField()

    def get_app_seller_owner(self, instance):
        return instance.application_from_seller.owner.username

    def get_app_buyer_owner(self, instance):
        return instance.application_from_buyer.owner.username

    def get_sebes(self, instance):
        if instance.stock_deal:
            return calc_sebes(instance)
        else:
            return 0

    def get_expense_bonus(self, instance):
        return instance.additional_expense.bonus

    def get_rounded_margin(self, instance):
        return "{:.2f}".format(instance.margin)

    def get_expense_logic_pay(self, instance):
        return instance.additional_expense.logic_pay

    def get_expense_logic_name(self, instance):
        return instance.additional_expense.logic_name

    def get_seller_manager(self, instance):
        return instance.seller.manager.username

    def get_buyer_manager(self, instance):
        return instance.buyer.manager.username

    def get_expense_total(self, instance):
        return instance.additional_expense.expense_total

    def get_expense_detail_json(self, instance):
        return instance.additional_expense.expense_detail_json

    def get_owner_name(self, instance):
        return instance.owner.username

    def get_buyer_name(self, instance):
        return instance.buyer.requisites.name

    def get_seller_name(self, instance):
        return instance.seller.requisites.name

    def get_logic_name(self, instance):
        return instance.current_logic.requisites.name

    def get_logic_inn(self, instance):
        return instance.current_logic.inn

    def get_sum_seller(self, instance):
        return get_sum_seller(instance)

    def get_sum_buyer(self, instance):
        return get_sum_buyer(instance)

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        for i in EGGS_CATS:
            if instance.__dict__[i]:
                representation[i] = int(instance.__dict__[i]) / 10
        return representation

    class Meta:
        model = BaseDealEggsModel
        fields = [
            "id",
            "status",
            "comment",
            "note_calc",
            "note_conf_calc",
            "deal_status",
            "is_active",
            "comment_json",
            "comment_detail",
            "subtruct_delivery",
            # 'log_status_calc_query', 'log_status_conf_calc_query',
            # 'log_status_deal_query',
            "is_active",
            "id_from_1c",
            "year_from_1c",
            "stock_deal",
            "application_from_buyer",
            "application_from_seller",
            "buyer",
            "seller",
            "owner",
            "entity",
            "current_logic",
            "additional_expense",
            "documents",
            "extra_manager_sell",
            "extra_manager_buy",
            "cash",
            "import_application",
            "calc_ready",
            "logic_confirmed",
            "deal_status_ready_to_change",
            "delivery_cost",
            "delivery_by_seller",
            "delivery_by_buyer",
            "delivery_form_payment",
            "delivery_type_of_payment",
            "delivery_date_from_seller",
            "delivery_date_to_buyer",
            "loading_address",
            "unloading_address",
            "actual_loading_date",
            "actual_unloading_date",
            "upd_incoming_1c",
            "upd_outgoing_1c",
            "logic_our_debt_for_app_contract",
            "logic_our_pay_amount",
            "logic_our_debt_UPD",
            "payback_day_for_us_logic",
            "postponement_pay_for_us",
            "postponement_pay_for_buyer",
            "margin",
            "rounded_margin",
            "payback_day_for_us",
            "payback_day_for_buyer",
            "deal_our_pay_amount",
            "deal_buyer_pay_amount",
            "deal_our_debt_UPD",
            "deal_buyer_debt_UPD",
            "shtamp_cB_white",
            "shtamp_cB_cream",
            "shtamp_cB_brown",
            "shtamp_c0_white",
            "shtamp_c0_cream",
            "shtamp_c0_brown",
            "shtamp_c1_white",
            "shtamp_c1_cream",
            "shtamp_c1_brown",
            "shtamp_c2_white",
            "shtamp_c2_cream",
            "shtamp_c2_brown",
            "shtamp_c3_white",
            "shtamp_c3_cream",
            "shtamp_c3_brown",
            "shtamp_dirt",
            "c0_box_size",
            "c1_box_size",
            "cB_white",
            "cB_cream",
            "cB_brown",
            "seller_cB_white_cost",
            "seller_cB_cream_cost",
            "seller_cB_brown_cost",
            "buyer_cB_white_cost",
            "buyer_cB_cream_cost",
            "buyer_cB_brown_cost",
            "c0_white",
            "c0_cream",
            "c0_brown",
            "seller_c0_white_cost",
            "seller_c0_cream_cost",
            "seller_c0_brown_cost",
            "buyer_c0_white_cost",
            "buyer_c0_cream_cost",
            "buyer_c0_brown_cost",
            "c1_white",
            "c1_cream",
            "c1_brown",
            "seller_c1_white_cost",
            "seller_c1_cream_cost",
            "seller_c1_brown_cost",
            "buyer_c1_white_cost",
            "buyer_c1_cream_cost",
            "buyer_c1_brown_cost",
            "c2_white",
            "c2_cream",
            "c2_brown",
            "seller_c2_white_cost",
            "seller_c2_cream_cost",
            "seller_c2_brown_cost",
            "buyer_c2_white_cost",
            "buyer_c2_cream_cost",
            "buyer_c2_brown_cost",
            "c3_white",
            "c3_cream",
            "c3_brown",
            "seller_c3_white_cost",
            "seller_c3_cream_cost",
            "seller_c3_brown_cost",
            "buyer_c3_white_cost",
            "buyer_c3_cream_cost",
            "buyer_c3_brown_cost",
            "cB_white_fermer",
            "cB_cream_fermer",
            "cB_brown_fermer",
            "c0_white_fermer",
            "c0_cream_fermer",
            "c0_brown_fermer",
            "c1_white_fermer",
            "c1_cream_fermer",
            "c1_brown_fermer",
            "dirt",
            "buyer_dirt_cost",
            "seller_dirt_cost",
            "dirt_nasechka",
            "buyer_dirt_nasechka_cost",
            "seller_dirt_nasechka_cost",
        ] + [
            "buyer_name",
            "seller_name",
            "owner_name",
            "logic_name",
            "logic_inn",
            "expense_total",
            "expense_detail_json",
            "documents_detail",
            "seller_manager",
            "buyer_manager",
            "sum_buyer",
            "sum_seller",
            "expense_logic_pay",
            "expense_logic_name",
            "expense_bonus",
            "sebes",
            "app_buyer_owner",
            "app_seller_owner",
        ]


class BaseDealEggsGetPaymentsSerializer(serializers.ModelSerializer):
    logic_name = serializers.ReadOnlyField(source="logic_name_orm")
    buyer_name = serializers.ReadOnlyField(source="buyer_name_orm")
    seller_name = serializers.ReadOnlyField(source="seller_name_orm")

    class Meta:
        model = BaseDealEggsModel
        fields = [
            "id",
            "deal_status",
            "cash",
            "entity",
            "seller",
            "buyer",
            "current_logic",
            "documents",
            "payback_day_for_us",
            "payback_day_for_buyer",
            "deal_our_pay_amount",
            "deal_buyer_pay_amount",
            "payback_day_for_us_logic",
            "logic_our_pay_amount",
            "seller_name",
            "buyer_name",
            "logic_name",
            "id_from_1c",
            "year_from_1c",
        ]


class BaseDealEggsFinanceDisciplineSellerSerializer(serializers.ModelSerializer):
    seller_name = serializers.ReadOnlyField(source="seller_name_orm")
    finance_discipline = serializers.SerializerMethodField()

    def get_finance_discipline(self, instance):
        fin_obj = FinanceDiscipline(instance, "seller")
        return fin_obj.main()

    class Meta:
        model = BaseDealEggsModel
        fields = [
            "id",
            "deal_status",
            "cash",
            "entity",
            "seller",
            "buyer",
            "current_logic",
            "documents",
            "payback_day_for_us",
            "payback_day_for_buyer",
            "deal_our_pay_amount",
            "deal_buyer_pay_amount",
            "payback_day_for_us_logic",
            "logic_our_pay_amount",
            "seller_name",
            "finance_discipline",
        ]


class BaseDealEggsFinanceDisciplineBuyerSerializer(serializers.ModelSerializer):
    buyer_name = serializers.ReadOnlyField(source="buyer_name_orm")
    finance_discipline = serializers.SerializerMethodField()

    def get_finance_discipline(self, instance):
        fin_obj = FinanceDiscipline(instance, "buyer")
        return fin_obj.main()

    class Meta:
        model = BaseDealEggsModel
        fields = [
            "id",
            "deal_status",
            "cash",
            "entity",
            "seller",
            "buyer",
            "current_logic",
            "documents",
            "payback_day_for_us",
            "payback_day_for_buyer",
            "deal_our_pay_amount",
            "deal_buyer_pay_amount",
            "payback_day_for_us_logic",
            "logic_our_pay_amount",
            "buyer_name",
            "finance_discipline",
        ]


class BaseDealEggsFinanceDisciplineLogicSerializer(serializers.ModelSerializer):
    logic_name = serializers.ReadOnlyField(source="logic_name_orm")
    finance_discipline = serializers.SerializerMethodField()

    def get_finance_discipline(self, instance):
        fin_obj = FinanceDiscipline(instance, "logic")
        return fin_obj.main()

    class Meta:
        model = BaseDealEggsModel
        fields = [
            "id",
            "deal_status",
            "cash",
            "entity",
            "seller",
            "buyer",
            "current_logic",
            "documents",
            "payback_day_for_us",
            "payback_day_for_buyer",
            "deal_our_pay_amount",
            "deal_buyer_pay_amount",
            "payback_day_for_us_logic",
            "logic_our_pay_amount",
            "logic_name",
            "finance_discipline",
        ]


class BaseDealBalanceSerializer(serializers.ModelSerializer):
    class Meta:
        model = BaseDealEggsModel
        fields = [
            "id",
            "deal_buyer_pay_amount",
            "documents",
            "cash",
            "logic_our_debt_UPD",
            "deal_buyer_debt_UPD",
            "payback_day_for_us",
            "payback_day_for_buyer",
            "deal_our_pay_amount",
            "deal_our_debt_UPD",
            "logic_our_pay_amount",
            "logic_our_debt_for_app_contract",
            "delivery_form_payment",
            "entity",
            "id_from_1c",
            "year_from_1c",
        ]


class CalculateEggsSerializerSideBar(serializers.ModelSerializer):
    title = serializers.SerializerMethodField()
    seller_name = serializers.ReadOnlyField(source="seller_name_orm")
    buyer_name = serializers.ReadOnlyField(source="buyer_name_orm")

    def get_title(self, instance):
        return "Просчет"

    class Meta:
        model = BaseDealEggsModel
        fields = ["id", "title", "seller_name", "buyer_name"]


class CalculateEggsSerializerSideBarObserver(serializers.ModelSerializer):
    title = serializers.SerializerMethodField()
    seller_name = serializers.SerializerMethodField()
    buyer_name = serializers.SerializerMethodField()

    def get_seller_name(self, instance):
        return instance.seller.requisites.name

    def get_buyer_name(self, instance):
        return instance.buyer.requisites.name

    def get_title(self, instance):
        return "Просчет"

    class Meta:
        model = BaseDealEggsModel
        fields = ["id", "title", "seller_name", "buyer_name"]


class ConfirmedCalculateEggsSerializerSideBarObserver(serializers.ModelSerializer):
    title = serializers.SerializerMethodField()
    seller_name = serializers.SerializerMethodField()
    buyer_name = serializers.SerializerMethodField()

    def get_seller_name(self, instance):
        return instance.seller.requisites.name

    def get_buyer_name(self, instance):
        return instance.buyer.requisites.name

    def get_title(self, instance):
        return "Подтвержденный просчет"

    class Meta:
        model = BaseDealEggsModel
        fields = ["id", "title", "seller_name", "buyer_name"]


class ConfirmedCalculateEggsSerializerSideBar(serializers.ModelSerializer):
    title = serializers.SerializerMethodField()
    seller_name = serializers.ReadOnlyField(source="seller_name_orm")
    buyer_name = serializers.ReadOnlyField(source="buyer_name_orm")

    def get_title(self, instance):
        return "Подтвержденный просчет"

    class Meta:
        model = BaseDealEggsModel
        fields = ["id", "title", "seller_name", "buyer_name"]


class DealEggsSerializerSideBar(serializers.ModelSerializer):
    title = serializers.SerializerMethodField()
    seller_name = serializers.ReadOnlyField(source="seller_name_orm")
    buyer_name = serializers.ReadOnlyField(source="buyer_name_orm")

    def get_title(self, instance):
        return "Сделка"

    class Meta:
        model = BaseDealEggsModel
        fields = ["id", "title", "seller_name", "buyer_name", "deal_status"]


class DealEggsSerializerSideBarObserver(serializers.ModelSerializer):
    title = serializers.SerializerMethodField()
    seller_name = serializers.SerializerMethodField()
    buyer_name = serializers.SerializerMethodField()

    def get_seller_name(self, instance):
        return instance.seller.requisites.name

    def get_buyer_name(self, instance):
        return instance.buyer.requisites.name

    def get_title(self, instance):
        return "Сделка"

    class Meta:
        model = BaseDealEggsModel
        fields = ["id", "title", "seller_name", "buyer_name", "deal_status"]


class DealOneCInputSerializer(serializers.Serializer):
    id_from_1c = serializers.CharField()
    year_from_1c = serializers.CharField()
    token = serializers.CharField()


class DealOneCOutPutSerializer(serializers.Serializer):
    result = serializers.JSONField()
