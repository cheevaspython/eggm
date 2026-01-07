from datetime import datetime

from general_layout.bases.models.entity import Entity
from general_layout.documents.models.docs_for_contragent import DocumentsContragentModel
from general_layout.documents.models.docs_for_deal import DocumentsDealModel


def get_mail_text(
    entity: Entity,
    client_name: str,
    pay_date: datetime,
    documents_deal: DocumentsDealModel,
    documents_contragent: DocumentsContragentModel,
    pay_amount: float,
) -> dict[str, str]:
    contract_data = documents_contragent.contract_preview
    upd_data = documents_deal.buyer_penalty_preview
    entity_text = f"{entity.name}"
    pay_date_text = f"{pay_date.strftime('%d-%m-%Y')}"
    contract_preview_text = f"{contract_data}"
    deal_doc_preview_text = f"{upd_data}|{pay_amount}"
    down_text = f"{entity.phone}|{entity.email}"
    return {
        "entity_text": entity_text,
        "body_text": "",
        "pay_date_text": pay_date_text,
        "contract_preview_text": contract_preview_text,
        "deal_doc_preview_text": deal_doc_preview_text,
        "down_text": down_text,
    }
