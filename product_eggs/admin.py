from django.contrib import admin

from product_eggs.models.balance import BalanceBaseClientEggs
from product_eggs.models.base_client import BuyerCardEggs, SellerCardEggs, LogicCardEggs
from product_eggs.models.applications import (
    ApplicationFromBuyerBaseEggs,
    ApplicationFromSellerBaseEggs,
)
from product_eggs.models.additional_expense import AdditionalExpenseEggs
from product_eggs.models.base_deal import BaseDealEggsModel
from product_eggs.models.comment import CommentEggs
from product_eggs.models.email_log import EmailLog
from product_eggs.models.entity import EntityEggs
from product_eggs.models.messages import MessageToUserEggs
from product_eggs.models.personal_area import PersonalSalaryBalanceEggs
from product_eggs.models.requisites import RequisitesEggs
from product_eggs.models.documents import (
    DocumentsDealEggsModel,
    DocumentsContractEggsModel,
)
from product_eggs.models.origins import OriginsDealEggs
from product_eggs.models.tails import TailsContragentModelEggs
from product_eggs.models.contact_person import ContactPersonEggs


@admin.register(PersonalSalaryBalanceEggs)
class PersonalSalaryBalanceEggsAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "entity",
        "current_manager",
    )
    search_fields = ["id"]


@admin.register(BalanceBaseClientEggs)
class BalanceBaseClientEggsAdmin(admin.ModelAdmin):
    list_display = ("id", "client_buyer", "entity", "client_seller", "client_logic")
    search_fields = ["id"]


@admin.register(ApplicationFromBuyerBaseEggs)
class ApplicationFromBuyerBaseEggsAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "current_buyer",
        "owner",
        "delivery_window_from",
        "delivery_window_until",
    )
    search_fields = ["id"]


@admin.register(BaseDealEggsModel)
class BaseDealEggsModelBaseEggsAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "seller",
        "buyer",
    )
    list_filter = ("cash", "status", "deal_status")
    search_fields = ["id"]


@admin.register(ApplicationFromSellerBaseEggs)
class ApplicationFromSellerBaseEggsAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "current_seller",
        "owner",
        "delivery_window_from",
        "delivery_window_until",
    )
    search_fields = ["id"]


@admin.register(MessageToUserEggs)
class MessageToUserEggsAdmin(admin.ModelAdmin):
    list_display = ("message_to", "message", "created_date")
    list_filter = ("created_date",)


class BuyerCardEggsAdminIsline(admin.TabularInline):
    model = BuyerCardEggs


@admin.register(RequisitesEggs)
class RequisitesEggsAdmin(admin.ModelAdmin):
    list_display = ("inn", "name")
    inlines = [BuyerCardEggsAdminIsline]


class BalanceInline(admin.StackedInline):
    model = BalanceBaseClientEggs
    extra = 0


@admin.register(BuyerCardEggs)
class BuyerCardEggsAdmin(admin.ModelAdmin):
    list_display = (
        "inn",
        "manager",
    )
    search_fields = ["inn", "requisites__name"]
    list_filter = (
        "inn",
        "requisites__name",
        "manager",
    )
    fieldsets = (
        (
            "Основная информация",
            {
                "fields": (
                    ("inn",),
                    ("contact_person",),
                    "manager",
                    "guest",
                    "comment",
                    "region",
                )
            },
        ),
        ("Платежная информация", {"fields": ("requisites", "documents_contract")}),
        (
            "Адреса складов",
            {
                "fields": (
                    "warehouse_address_1",
                    "warehouse_address_2",
                    "warehouse_address_3",
                )
            },
        ),
    )
    inlines = [BalanceInline]


@admin.register(SellerCardEggs)
class SellerCardEggsAdmin(admin.ModelAdmin):
    list_display = (
        "inn",
        "manager",
    )
    search_fields = ["inn", "requisites__name"]
    list_filter = (
        "inn",
        "requisites__name",
        "manager",
    )
    fieldsets = (
        (
            "Основная информация",
            {
                "fields": (
                    ("inn",),
                    ("contact_person",),
                    "manager",
                    "guest",
                    "comment",
                    "region",
                )
            },
        ),
        (
            "Платежная информация",
            {
                "fields": (
                    "requisites",
                    "documents_contract",
                    "documents",
                )
            },
        ),
        (
            "Адреса производств",
            {"fields": ("prod_address_1", "prod_address_2", "prod_address_3")},
        ),
    )
    inlines = [BalanceInline]


@admin.register(LogicCardEggs)
class LogicCardEggsAdmin(admin.ModelAdmin):
    list_display = (
        "inn",
        "manager",
    )
    search_fields = ["inn", "requisites__name"]
    list_filter = (
        "inn",
        "requisites__name",
        "manager",
    )
    fieldsets = (
        (
            "Основная информация",
            {
                "fields": (
                    ("inn",),
                    ("contact_person",),
                    "manager",
                    "guest",
                    "comment",
                    "region",
                )
            },
        ),
        ("Платежная информация", {"fields": ("requisites", "documents_contract")}),
    )


admin.site.register(
    [
        AdditionalExpenseEggs,
        DocumentsDealEggsModel,
        OriginsDealEggs,
        DocumentsContractEggsModel,
        TailsContragentModelEggs,
        CommentEggs,
        ContactPersonEggs,
        EntityEggs,
        EmailLog,
    ]
)
