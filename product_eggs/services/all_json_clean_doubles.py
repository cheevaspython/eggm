from typing import Iterable

from product_eggs.models.documents import (
    DocumentsContractEggsModel,
    DocumentsDealEggsModel,
)
from product_eggs.models.tails import TailsContragentModelEggs
from product_eggs.services.documents.cleaner import clean_jsonfield


def remove_doubles(
    model_queryset: Iterable[
        TailsContragentModelEggs | DocumentsDealEggsModel | DocumentsContractEggsModel
    ],
) -> None:
    for cur_model in model_queryset:
        try:
            new_data = clean_jsonfield(cur_model.data_number_json)
            cur_model.data_number_json = new_data
            new_data_cash = clean_jsonfield(cur_model.data_number_json_cash)
            cur_model.data_number_json_cash = new_data_cash
            cur_model.save()
        except Exception:
            pass


def remove_all():
    tail_qry = TailsContragentModelEggs.objects.all()
    deal_qry = DocumentsDealEggsModel.objects.all()
    docs_qry = DocumentsContractEggsModel.objects.all()
    remove_doubles(tail_qry)
    remove_doubles(deal_qry)
    remove_doubles(docs_qry)
