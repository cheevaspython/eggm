from product_eggs.models.base_deal import BaseDealEggsModel
from product_eggs.models.documents import DocumentsContractEggsModel


class DocContractJsonsFinder:
    """
    1. init -> deal_id, doc_contract_id, doc (date, cash, number) #pay_quatity?, #entity???
    2. search json
    3. return: json_hash
    """

    def __init__(
        self,
        date: str,
        cash: bool,
        number: str,
        doc_type: str,
        deal: BaseDealEggsModel,
        doc_contract: DocumentsContractEggsModel,
    ) -> None:
        self.date = date
        self.cash = cash
        self.number = number
        self.deal = deal
        self.doc_type = doc_type
        self.doc_contract = doc_contract
        self.hash_keys = []

    def _get_json(self) -> dict:
        if self.cash:
            return self.doc_contract.data_number_json_cash
        else:
            return self.doc_contract.data_number_json

    def _search(self):
        contract_json = self._get_json()
        for hash, value in contract_json.items():
            if (
                value["date"] == self.date
                and value["number"] == self.number
                and value["doc_type"] == self.doc_type
            ):
                self.hash_keys.append(hash)

    def main(self) -> list:
        self._search()
        return self.hash_keys
