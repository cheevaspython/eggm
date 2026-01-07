import uuid
from abc import ABC, abstractmethod
from dataclasses import asdict
from datetime import datetime
from typing import Union

from product_eggs.models.documents import (
    DocumentsContractEggsModel,
    DocumentsDealEggsModel,
)
from product_eggs.models.base_client import BuyerCardEggs, LogicCardEggs, SellerCardEggs
from product_eggs.models.personal_area import PersonalSalaryBalanceEggs
from product_eggs.services.data_class.data_class import (
    AccrualSalaryJson,
    IssuedSalaryJson,
)
from product_eggs.services.data_class.data_class_documents import (
    PayOrderDataForSave,
    PayOrderDataForSaveMultiClear,
)
from product_eggs.services.decorators import try_decorator_param
from product_eggs.services.validationerror import custom_error


class DataNumberJsonUpdaterInterface(ABC):
    """
    Интерфейс работы с балансом клиента.
    """

    @abstractmethod
    @try_decorator_param(("AttributeError",))
    def data_number_json_saver(self):
        """
        Cохраняет данные по значимым платежным документам.
        """


class DataNumberJsonSaver(DataNumberJsonUpdaterInterface):
    """
    Save important json data to Deal / DocsDeal
    """

    def __init__(
        self,
        docs_nums_date: PayOrderDataForSaveMultiClear | PayOrderDataForSave,
        instance: DocumentsDealEggsModel | DocumentsContractEggsModel,
        cash: bool = False,
        general_uuid: str | None = None,
        delta: float = 0,
    ) -> None:
        self.delta = delta
        self.docs_nums_date_dict = asdict(docs_nums_date)
        # self.docs_nums_date_dict.pop('correct_fields')
        self.update_pay_amount_if_delta()
        self.instance = instance
        self.cash = cash
        if general_uuid:
            self.general_uuid = general_uuid
        else:
            self.general_uuid = str(datetime.today())[:-7] + " , " + str(uuid.uuid4())

    def update_pay_amount_if_delta(self):
        try:
            self.docs_nums_date_dict["pay_quantity"] += self.delta
        except KeyError:
            print("ERROR IN DataNumberJsonSsver")

    def data_number_json_saver(self):
        if self.cash:
            self.instance.data_number_json_cash.update(
                {self.general_uuid: self.docs_nums_date_dict}
            )
            self.instance.save()
        else:
            self.instance.data_number_json.update(
                {self.general_uuid: self.docs_nums_date_dict}
            )
            self.instance.save()

    def multy_pay_json_saver(self):
        if isinstance(self.instance, DocumentsContractEggsModel):
            self.instance.multy_pay_json.update(
                {self.general_uuid: self.docs_nums_date_dict}
            )
            self.instance.save()


class SalaryJsonSaver(DataNumberJsonUpdaterInterface):
    """
    Save salary json data to PA model
    """

    def __init__(
        self,
        salary_data: AccrualSalaryJson | IssuedSalaryJson,
        manager_balance: PersonalSalaryBalanceEggs,
    ):
        self.manager_balance = manager_balance
        self.salary_data = salary_data
        self.key = str(uuid.uuid4())
        if isinstance(self.salary_data, IssuedSalaryJson):
            self.type = "IssuedSalary"
        elif isinstance(self.salary_data, AccrualSalaryJson):
            self.type = "AccrualSalary"
        else:
            raise custom_error("SalaryJsonSaver, wrong dataclass", 433)

    def _convert_to_history_json(self) -> dict:
        result = asdict(self.salary_data)
        result["edit_dt"] = str(datetime.today())[:-7]
        result["type"] = self.type
        return result

    def data_number_json_saver(self):
        self.manager_balance.history.update({self.key: self._convert_to_history_json()})
        self.manager_balance.save()


def create_docs_conteragent_model(
    instance: Union[BuyerCardEggs, SellerCardEggs, LogicCardEggs]
) -> None:
    """
    Создает внешний ключ на модель DocumentsContractEggsModel.
    """
    instance.documents_contract = DocumentsContractEggsModel.objects.create()
    instance.save()
