import logging

from general_layout.tails.tail_client import TailsContragentModel
from product_eggs.tasks.client_balance_changer import change_client_balance_tail

logger = logging.getLogger("debug_log")


class TailsContragentModelEggs(TailsContragentModel):

    class Meta:
        db_table = "TailsContragentModelEggs"
        verbose_name = "Депозит"
        verbose_name_plural = "Депозиты"
        ordering = ["pk"]

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        try:
            # change_client_balance_tail.delay(self.pk)
            change_client_balance_tail(self.pk)
        except Exception as e:
            pass
            logger.debug("cant_change_balance in tail save")

    def __str__(self):
        return f"Депозит № {self.pk}"
