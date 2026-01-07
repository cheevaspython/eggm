from django.db import models

from product_eggs.services.validation.validate_fields import (
    validate_c0_and_cB_count_box, validate_c1_to_dirt_count_box
)


class AbstractProductEggs(models.Model):

    class Meta:
        abstract = True

    SHTAMP = (
        (1, 'Безликий'),
        (2, 'Подписанный'),
        (3, 'Без штампа'),
        (4, 'Любой'),
    )
    shtamp_cB_white = models.PositiveSmallIntegerField(
        choices=SHTAMP, default=1,
        verbose_name='Штамп cB белые',
    )
    shtamp_cB_cream = models.PositiveSmallIntegerField(
        choices=SHTAMP, default=1,
        verbose_name='Штамп cB кремовые',
    )
    shtamp_cB_brown = models.PositiveSmallIntegerField(
        choices=SHTAMP, default=1,
        verbose_name='Штамп cB коричневые',
    )
    shtamp_c0_white = models.PositiveSmallIntegerField(
        choices=SHTAMP, default=1,
        verbose_name='Штамп c0 белые',
    )
    shtamp_c0_cream = models.PositiveSmallIntegerField(
        choices=SHTAMP, default=1,
        verbose_name='Штамп c0 кремовые',
    )
    shtamp_c0_brown = models.PositiveSmallIntegerField(
        choices=SHTAMP, default=1,
        verbose_name='Штамп c0 коричневые',
    )
    shtamp_c1_white = models.PositiveSmallIntegerField(
        choices=SHTAMP, default=1,
        verbose_name='Штамп c1 белые',
    )
    shtamp_c1_cream = models.PositiveSmallIntegerField(
        choices=SHTAMP, default=1,
        verbose_name='Штамп c1 кремовые',
    )
    shtamp_c1_brown = models.PositiveSmallIntegerField(
        choices=SHTAMP, default=1,
        verbose_name='Штамп c1 коричневые',
    )
    shtamp_c2_white = models.PositiveSmallIntegerField(
        choices=SHTAMP, default=1,
        verbose_name='Штамп c2 белые',
    )
    shtamp_c2_cream = models.PositiveSmallIntegerField(
        choices=SHTAMP, default=1,
        verbose_name='Штамп c2 кремовые',
    )
    shtamp_c2_brown = models.PositiveSmallIntegerField(
        choices=SHTAMP, default=1,
        verbose_name='Штамп c2 коричневые',
    )
    shtamp_c3_white = models.PositiveSmallIntegerField(
        choices=SHTAMP, default=1,
        verbose_name='Штамп c3 белые',
    )
    shtamp_c3_cream = models.PositiveSmallIntegerField(
        choices=SHTAMP, default=1,
        verbose_name='Штамп c3 кремовые',
    )
    shtamp_c3_brown = models.PositiveSmallIntegerField(
        choices=SHTAMP, default=1,
        verbose_name='Штамп c3 коричневые',
    )
    shtamp_dirt = models.PositiveSmallIntegerField(
        choices=SHTAMP, default=1,
        verbose_name='Штамп грязь',
    )
    cB_white = models.PositiveIntegerField(
        verbose_name='Яйца СВ белые, в штуках:',
        validators=[validate_c0_and_cB_count_box],
        default=0,
    )
    cB_white_fermer = models.BooleanField(
        editable=True, default=False,
        verbose_name='Деревенское',
    )
    cB_cream = models.PositiveIntegerField(
        verbose_name='Яйца СВ кремовые, в штуках:',
        validators=[validate_c0_and_cB_count_box],
        default=0,
    )
    cB_cream_fermer = models.BooleanField(
        editable=True, default=False,
        verbose_name='Деревенское',
    )
    cB_brown = models.PositiveIntegerField(
        verbose_name='Яйца СВ коричневые, в штуках:',
        validators=[validate_c0_and_cB_count_box],
        default=0,
    )
    cB_brown_fermer = models.BooleanField(
        editable=True, default=False,
        verbose_name='Деревенское',
    )
    c0_white = models.PositiveIntegerField(
        verbose_name='Яйца С0 белые, в штуках:',
        default=0,
    )
    c0_white_fermer = models.BooleanField(
        editable=True, default=False,
        verbose_name='Деревенское',
    )
    c0_cream = models.PositiveIntegerField(
        verbose_name='Яйца С0 кремовые, в штуках:',
        default=0,
    )
    c0_cream_fermer = models.BooleanField(
        editable=True, default=False,
        verbose_name='Деревенское',
    )
    c0_brown = models.PositiveIntegerField(
        verbose_name='Яйца С0 коричневые, в штуках:',
        default=0,
    )
    c0_brown_fermer = models.BooleanField(
        editable=True, default=False,
        verbose_name='Деревенское',
    )
    c1_white = models.PositiveIntegerField(
        verbose_name='Яйца С1 белые, в штуках:',
        validators=[validate_c1_to_dirt_count_box],
        default=0,
    )
    c1_white_fermer = models.BooleanField(
        editable=True, default=False,
        verbose_name='Деревенское',
    )
    c1_cream = models.PositiveIntegerField(
        verbose_name='Яйца С1 кремовые, в штуках:',
        validators=[validate_c1_to_dirt_count_box],
        default=0,
    )
    c1_cream_fermer = models.BooleanField(
        editable=True, default=False,
        verbose_name='Деревенское',
    )
    c1_brown = models.PositiveIntegerField(
        verbose_name='Яйца С1 коричневые, в штуках:',
        validators=[validate_c1_to_dirt_count_box],
        default=0,
    )
    c1_brown_fermer = models.BooleanField(
        editable=True, default=False,
        verbose_name='Деревенское',
    )
    c2_white = models.PositiveIntegerField(
        verbose_name='Яйца С2 белые, в штуках:',
        validators=[validate_c1_to_dirt_count_box],
        default=0,
    )
    c2_cream = models.PositiveIntegerField(
        verbose_name='Яйца С2 кремовые, в штуках:',
        validators=[validate_c1_to_dirt_count_box],
        default=0,
    )
    c2_brown = models.PositiveIntegerField(
        verbose_name='Яйца С2 коричневые, в штуках:',
        validators=[validate_c1_to_dirt_count_box],
        default=0,
    )
    c3_white = models.PositiveIntegerField(
        verbose_name='Яйца С3 белые, в штуках:',
        validators=[validate_c1_to_dirt_count_box],
        default=0,
    )
    c3_cream = models.PositiveIntegerField(
        verbose_name='Яйца С3 кремовые, в штуках:',
        validators=[validate_c1_to_dirt_count_box],
        default=0,
    )
    c3_brown = models.PositiveIntegerField(
        verbose_name='Яйца С3 коричневые, в штуках:',
        validators=[validate_c1_to_dirt_count_box],
        default=0,
    )
    dirt = models.PositiveIntegerField(
        verbose_name='Грязь, в штуках:',
        validators=[validate_c1_to_dirt_count_box],
        default=0,
    )
    dirt_nasechka = models.PositiveIntegerField(
        verbose_name='Насечка, в штуках:',
        validators=[validate_c1_to_dirt_count_box],
        default=0,
    )
    seller_cB_white_cost = models.FloatField(
        verbose_name='Стоимость закупки за штуку', default=0,
    )
    seller_cB_cream_cost = models.FloatField(
        verbose_name='Стоимость закупки за штуку', default=0,
    )
    seller_cB_brown_cost = models.FloatField(
        verbose_name='Стоимость закупки за штуку', default=0,
    )
    seller_c0_white_cost = models.FloatField(
        verbose_name='Стоимость закупки за штуку', default=0,
    )
    seller_c0_cream_cost = models.FloatField(
        verbose_name='Стоимость закупки за штуку', default=0,
    )
    seller_c0_brown_cost = models.FloatField(
        verbose_name='Стоимость закупки за штуку', default=0,
    )
    seller_c1_white_cost = models.FloatField(
        verbose_name='Стоимость закупки за штуку', default=0,
    )
    seller_c1_cream_cost = models.FloatField(
        verbose_name='Стоимость закупки за штуку', default=0,
    )
    seller_c1_brown_cost = models.FloatField(
        verbose_name='Стоимость закупки за штуку', default=0,
    )
    seller_c2_white_cost = models.FloatField(
        verbose_name='Стоимость закупки за штуку', default=0,
    )
    seller_c2_cream_cost = models.FloatField(
        verbose_name='Стоимость закупки за штуку', default=0,
    )
    seller_c2_brown_cost = models.FloatField(
        verbose_name='Стоимость закупки за штуку', default=0,
    )
    seller_c3_white_cost = models.FloatField(
        verbose_name='Стоимость закупки за штуку', default=0,
    )
    seller_c3_cream_cost = models.FloatField(
        verbose_name='Стоимость закупки за штуку', default=0,
    )
    seller_c3_brown_cost = models.FloatField(
        verbose_name='Стоимость закупки за штуку', default=0,
    )
    seller_dirt_cost = models.FloatField(
        verbose_name='Стоимость закупки за штуку', default=0,
    )
    seller_dirt_nasechka_cost = models.FloatField(
        verbose_name='Стоимость закупки за штуку', default=0,
    )
    buyer_cB_white_cost = models.FloatField(
        verbose_name='Стоимость продажи за штуку', default=0,
    )
    buyer_cB_cream_cost = models.FloatField(
        verbose_name='Стоимость продажи за штуку', default=0,
    )
    buyer_cB_brown_cost = models.FloatField(
        verbose_name='Стоимость продажи за штуку', default=0,
    )
    buyer_c0_white_cost = models.FloatField(
        verbose_name='Стоимость продажи за штуку', default=0,
    )
    buyer_c0_cream_cost = models.FloatField(
        verbose_name='Стоимость продажи за штуку', default=0,
    )
    buyer_c0_brown_cost = models.FloatField(
        verbose_name='Стоимость продажи за штуку', default=0,
    )
    buyer_c1_white_cost = models.FloatField(
        verbose_name='Стоимость продажи за штуку', default=0,
    )
    buyer_c1_cream_cost = models.FloatField(
        verbose_name='Стоимость продажи за штуку', default=0,
    )
    buyer_c1_brown_cost = models.FloatField(
        verbose_name='Стоимость продажи за штуку', default=0,
    )
    buyer_c2_white_cost = models.FloatField(
        verbose_name='Стоимость продажи за штуку', default=0,
    )
    buyer_c2_cream_cost = models.FloatField(
        verbose_name='Стоимость продажи за штуку', default=0,
    )
    buyer_c2_brown_cost = models.FloatField(
        verbose_name='Стоимость продажи за штуку', default=0,
    )
    buyer_c3_white_cost = models.FloatField(
        verbose_name='Стоимость продажи за штуку', default=0,
    )
    buyer_c3_cream_cost = models.FloatField(
        verbose_name='Стоимость продажи за штуку', default=0,
    )
    buyer_c3_brown_cost = models.FloatField(
        verbose_name='Стоимость продажи за штуку', default=0,
    )
    buyer_dirt_cost = models.FloatField(
        verbose_name='Стоимость продажи за штуку', default=0,
    )
    buyer_dirt_nasechka_cost = models.FloatField(
        verbose_name='Стоимость продажи за штуку', default=0,
    )
