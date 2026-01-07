from django.db import models


class GeneralProducts(models.Model):

    class Meta:
        abstract = True

    # need to hub products !!!
    # seller = models.ForeignKey(
    #     SellerCardEggs, on_delete=models.PROTECT,
    #     verbose_name='Продавец',
    # )

    # eggs ...
    # ne_eggs ...
