from typing import OrderedDict

from product_eggs.models.base_deal import BaseDealEggsModel
from product_eggs.models.documents import DocumentsContractEggsModel
from product_eggs.services.one_c.errors import ClientTypeError, DocContractError


def get_doc_contract(
    validated_data: OrderedDict,
    deal: BaseDealEggsModel,
) -> DocumentsContractEggsModel:

    try:
        match validated_data["tmp_json"]["client_type"]:
            case "seller":
                doc_contract = deal.seller.documents_contract
            case "buyer":
                doc_contract = deal.buyer.documents_contract
            case "logic":
                if deal.current_logic:
                    doc_contract = deal.current_logic.documents_contract
                raise
            case _:
                raise ClientTypeError()

        if isinstance(doc_contract, DocumentsContractEggsModel):
            return doc_contract
        else:
            raise DocContractError()
    except (AttributeError, KeyError):
        raise DocContractError()
