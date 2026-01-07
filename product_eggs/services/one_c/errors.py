from dataclasses import dataclass

from product_eggs.services.one_c.abs_error import ApplicationError


@dataclass(eq=False)
class ClientTypeError(ApplicationError):

    @property
    def message(self):
        return "Неверный тип клиента."


@dataclass(eq=False)
class DocContractError(ApplicationError):

    @property
    def message(self):
        return "Ошибка получения док. контракта."


@dataclass(eq=False)
class DocDealError(ApplicationError):

    @property
    def message(self):
        return "Ошибка получения док. сделки."


@dataclass(eq=False)
class DocDealFlagError(ApplicationError):

    @property
    def message(self):
        return "Ошибка изменения payment_order_outcoming_bool."


@dataclass(eq=False)
class DataParseError(ApplicationError):

    @property
    def message(self):
        return "Ошибка парсинга входных данных."


@dataclass(eq=False)
class DataParseTailError(ApplicationError):

    @property
    def message(self):
        return "Ошибка парсинга входных данных. (Tail construct)"


@dataclass(eq=False)
class DataParseUPDcashError(ApplicationError):

    @property
    def message(self):
        return "Ошибка парсинга входных данных (UPD cash)."


@dataclass(eq=False)
class DataParseCashError(ApplicationError):

    @property
    def message(self):
        return "Ошибка парсинга входных данных (cash field)."


@dataclass(eq=False)
class DataParserGetBalanceError(ApplicationError):

    @property
    def message(self):
        return "Ошибка получения баланса клиента."


@dataclass(eq=False)
class CashTmpAndDealError(ApplicationError):
    deal_number: int

    @property
    def message(self):
        return f"Ошибка форм: сделка №{self.deal_number}."


@dataclass(eq=False)
class GetClientError(ApplicationError):

    @property
    def message(self):
        return "Ошибка получения клиента."


@dataclass(eq=False)
class TmpJsonDocTypeError(ApplicationError):

    @property
    def message(self):
        return "Ошибка doc_type в данных."


@dataclass(eq=False)
class ClientDocContractError(ApplicationError):

    @property
    def message(self):
        return "У клиента отсутствует doc_contract."


@dataclass(eq=False)
class CheckValDataContractError(ApplicationError):

    @property
    def message(self):
        return "Ошибка в подсчете или сохранении платежных документов."


@dataclass(eq=False)
class DealEntityError(ApplicationError):

    @property
    def message(self):
        return "У сделки отсутствует юр. лицо."


@dataclass(eq=False)
class BaseDealGetError(ApplicationError):

    @property
    def message(self):
        return "Ошибка получения сделки."


@dataclass(eq=False)
class OneCNumError(ApplicationError):

    @property
    def message(self):
        return "Отсутствует номер 1С."
