import json

from django.db.models.expressions import RawSQL

from product_eggs.models.documents import DocumentsDealEggsModel


def get_by_oneCnums(id_from_1c: str, year_from_1c: str) -> list[dict]:

    deal_documents_query = DocumentsDealEggsModel.objects.filter(
        dealmodel__id_from_1c=id_from_1c,
        dealmodel__year_from_1c=year_from_1c,
    ).annotate(
        filtered_data=RawSQL(
            """
                SELECT jsonb_object_agg(key, value)
                FROM jsonb_each(data_number_json)
                WHERE value->>'doc_type' = 'payment_order_outcoming'
                """,
            (),
        )
    )
    result_list = []

    # Вывод результата
    for deal in deal_documents_query:
        result_list.append(json.loads(deal.filtered_data))

    return result_list
