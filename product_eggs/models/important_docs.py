from general_layout.documents.models.important_docs import PaymentsModel, UPDModel


class PaymentsModelEggs(PaymentsModel):

    class Meta:
        db_table = 'PaymentsModelEggs'
        verbose_name = 'Поступление/списание денежных средств'
        verbose_name_plural = 'Поступление/списание денежных средств'
        ordering = ['pk']

    def __str__(self):
        return f'Поступление/списание денежных средств №{self.number}'


class UPDModelEggs(UPDModel):

    class Meta:
        db_table = 'UPDModelEggs'
        verbose_name = 'Поступление/Реализация Товаров и Услуг'
        verbose_name_plural = 'Поступление/Реализация Товаров и Услуг'
        ordering = ['pk']

    def __str__(self):
        return f'Поступление/Реализация Товаров и Услуг №{self.number}'
