from general_layout.deal.models.additional_expense import AdditionalExpense


class AdditionalExpenseEggs(AdditionalExpense):
    class Meta:
        db_table = "additional_expense"
        verbose_name = "Доп Расход"
        verbose_name_plural = "Доп Расход"
        ordering = ["pk"]

    def save(self, *args, **kwargs):
        self.expense_total = self.expense_total_form_1 + self.expense_total_form_2

        super().save(*args, **kwargs)
        try:
            self.base_deal_model.save()  # TODO or add call task margin
        except Exception:  # TODO add cur exception
            pass

    def __str__(self):
        return f"Доп Расход №{self.pk}"
