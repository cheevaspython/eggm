"""Calc margin in deal"""

from django.db.models import Model


def calculate_margin(
    instance: Model,
    no_delivery: bool = False,
) -> float:
    """
    Высчитывает маржу стоимостей закупки и продажи плюс стоимость доставки.
    Также учитывает НДС.
    """
    from product_eggs.models.base_deal import BaseDealEggsModel
    from product_eggs.services.base_deal.deal_services import (
        calc_expense_total_for_margin,
    )

    if isinstance(instance, BaseDealEggsModel):
        if instance.additional_expense:
            expense_total = calc_expense_total_for_margin(
                cur_expense=instance.additional_expense,
                cash=instance.cash,
            )
        else:
            expense_total = 0

        if instance.deal_our_debt_UPD:
            purchase_price_with_tax = instance.deal_our_debt_UPD
        else:
            purchase_price_with_tax = (
                instance.cB_white / 10 * instance.seller_cB_white_cost
                + instance.cB_cream / 10 * instance.seller_cB_cream_cost
                + instance.cB_brown / 10 * instance.seller_cB_brown_cost
                + instance.c0_white / 10 * instance.seller_c0_white_cost
                + instance.c0_cream / 10 * instance.seller_c0_cream_cost
                + instance.c0_brown / 10 * instance.seller_c0_brown_cost
                + instance.c1_white / 10 * instance.seller_c1_white_cost
                + instance.c1_cream / 10 * instance.seller_c1_cream_cost
                + instance.c1_brown / 10 * instance.seller_c1_brown_cost
                + instance.c2_white / 10 * instance.seller_c2_white_cost
                + instance.c2_cream / 10 * instance.seller_c2_cream_cost
                + instance.c2_brown / 10 * instance.seller_c2_brown_cost
                + instance.c3_white / 10 * instance.seller_c3_white_cost
                + instance.c3_cream / 10 * instance.seller_c3_cream_cost
                + instance.c3_brown / 10 * instance.seller_c3_brown_cost
                + instance.dirt / 10 * instance.seller_dirt_cost
                + instance.dirt_nasechka / 10 * instance.seller_dirt_nasechka_cost
            )

        # TODO mb upd logic need to check
        tax_seller = round((purchase_price_with_tax / 110) * 10, 2)
        purchase_price_tax_free = purchase_price_with_tax - tax_seller

        delivery_with_tax = instance.delivery_cost

        match instance.delivery_form_payment:
            case 1:
                tax_delivery = (delivery_with_tax / 120) * 20
            case 2:
                tax_delivery = 0
            case 3:
                tax_delivery = 0
            case 4:
                tax_delivery = round((delivery_with_tax / 107) * 7, 2)
            case 5:
                tax_delivery = round((delivery_with_tax / 105) * 5, 2)
            case _:
                tax_delivery = 0

        delivery_tax_free = delivery_with_tax - tax_delivery

        if no_delivery or instance.subtruct_delivery:
            delivery_tax_free = 0

        production_cost_tax_free = (
            purchase_price_tax_free + delivery_tax_free + expense_total
        )
        tax_paid = tax_seller + tax_delivery

        if instance.deal_buyer_debt_UPD:
            sales_price_whith_tax = instance.deal_buyer_debt_UPD
        else:
            sales_price_whith_tax = (
                instance.cB_white / 10 * instance.buyer_cB_white_cost
                + instance.cB_cream / 10 * instance.buyer_cB_cream_cost
                + instance.cB_brown / 10 * instance.buyer_cB_brown_cost
                + instance.c0_white / 10 * instance.buyer_c0_white_cost
                + instance.c0_cream / 10 * instance.buyer_c0_cream_cost
                + instance.c0_brown / 10 * instance.buyer_c0_brown_cost
                + instance.c1_white / 10 * instance.buyer_c1_white_cost
                + instance.c1_cream / 10 * instance.buyer_c1_cream_cost
                + instance.c1_brown / 10 * instance.buyer_c1_brown_cost
                + instance.c2_white / 10 * instance.buyer_c2_white_cost
                + instance.c2_cream / 10 * instance.buyer_c2_cream_cost
                + instance.c2_brown / 10 * instance.buyer_c2_brown_cost
                + instance.c3_white / 10 * instance.buyer_c3_white_cost
                + instance.c3_cream / 10 * instance.buyer_c3_cream_cost
                + instance.c3_brown / 10 * instance.buyer_c3_brown_cost
                + instance.dirt / 10 * instance.buyer_dirt_cost
                + instance.dirt_nasechka / 10 * instance.buyer_dirt_nasechka_cost
            )

        tax_buyer = (sales_price_whith_tax / 110) * 10
        sales_price_tax_free = sales_price_whith_tax - tax_buyer

        margin_tax_free = sales_price_tax_free - production_cost_tax_free
        tax_difference = tax_paid - tax_buyer

        margin = margin_tax_free + tax_difference

        try:
            if cur_pay := instance.additional_expense.logic_pay:
                margin -= cur_pay
        except AttributeError:
            pass
        try:
            if cur_pay := instance.additional_expense.bonus:
                margin -= cur_pay
        except AttributeError:
            pass

        if margin > 0:
            return 0 if margin < 1 else round(margin, 4)
        else:
            return 0

    return 0


def calculate_margin_import(instance) -> float:
    """
    Высчитывает маржу стоимостей закупки и продажи плюс стоимость доставки.
    Также учитывает НДС.
    Формула импорта.
    """
    from product_eggs.models.base_deal import BaseDealEggsModel
    from product_eggs.services.base_deal.deal_services import (
        calc_expense_total_for_margin,
    )

    if isinstance(instance, BaseDealEggsModel):
        if instance.additional_expense:
            expense_total = calc_expense_total_for_margin(instance.additional_expense)
        else:
            expense_total = 0

        purchase_price = (
            instance.cB_white / 10 * instance.seller_cB_white_cost
            + instance.cB_cream / 10 * instance.seller_cB_cream_cost
            + instance.cB_brown / 10 * instance.seller_cB_brown_cost
            + instance.c0_white / 10 * instance.seller_c0_white_cost
            + instance.c0_cream / 10 * instance.seller_c0_cream_cost
            + instance.c0_brown / 10 * instance.seller_c0_brown_cost
            + instance.c1_white / 10 * instance.seller_c1_white_cost
            + instance.c1_cream / 10 * instance.seller_c1_cream_cost
            + instance.c1_brown / 10 * instance.seller_c1_brown_cost
            + instance.c2_white / 10 * instance.seller_c2_white_cost
            + instance.c2_cream / 10 * instance.seller_c2_cream_cost
            + instance.c2_brown / 10 * instance.seller_c2_brown_cost
            + instance.c3_white / 10 * instance.seller_c3_white_cost
            + instance.c3_cream / 10 * instance.seller_c3_cream_cost
            + instance.c3_brown / 10 * instance.seller_c3_brown_cost
            + instance.dirt / 10 * instance.seller_dirt_cost
            + instance.dirt_nasechka / 10 * instance.seller_dirt_nasechka_cost
        )

        delivery_price = instance.delivery_cost

        production_cost = purchase_price + delivery_price + expense_total

        sales_price_whith_tax = (
            instance.cB_white / 10 * instance.buyer_cB_white_cost
            + instance.cB_cream / 10 * instance.buyer_cB_cream_cost
            + instance.cB_brown / 10 * instance.buyer_cB_brown_cost
            + instance.c0_white / 10 * instance.buyer_c0_white_cost
            + instance.c0_cream / 10 * instance.buyer_c0_cream_cost
            + instance.c0_brown / 10 * instance.buyer_c0_brown_cost
            + instance.c1_white / 10 * instance.buyer_c1_white_cost
            + instance.c1_cream / 10 * instance.buyer_c1_cream_cost
            + instance.c1_brown / 10 * instance.buyer_c1_brown_cost
            + instance.c2_white / 10 * instance.buyer_c2_white_cost
            + instance.c2_cream / 10 * instance.buyer_c2_cream_cost
            + instance.c2_brown / 10 * instance.buyer_c2_brown_cost
            + instance.c3_white / 10 * instance.buyer_c3_white_cost
            + instance.c3_cream / 10 * instance.buyer_c3_cream_cost
            + instance.c3_brown / 10 * instance.buyer_c3_brown_cost
            + instance.dirt / 10 * instance.buyer_dirt_cost
            + instance.dirt_nasechka / 10 * instance.buyer_dirt_nasechka_cost
        )

        tax_buyer = (sales_price_whith_tax / 110) * 10
        sales_price_tax_free = sales_price_whith_tax - tax_buyer

        margin = sales_price_tax_free - production_cost
        try:
            if cur_pay := instance.additional_expense.logic_pay:
                margin -= cur_pay
        except AttributeError:
            pass
        try:
            if cur_pay := instance.additional_expense.bonus:
                margin -= cur_pay
        except AttributeError:
            pass

        if margin > 0:
            return 0 if margin < 1 else round(margin, 4)
        else:
            return 0

    return 0
