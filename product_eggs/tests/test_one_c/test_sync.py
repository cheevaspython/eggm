from typing import OrderedDict

from django.test import TestCase

from product_eggs.models.base_deal import BaseDealEggsModel
from product_eggs.models.documents import (
    DocumentsContractEggsModel,
    DocumentsDealEggsModel,
)
from product_eggs.services.one_c.errors import OneCNumError
from product_eggs.services.one_c.get_doccontract import get_doc_contract
from product_eggs.services.one_c.interactor import OneCInteractor
from product_eggs.tests.create_models import TestModelCreator
from product_eggs.tests.test_one_c.test_data import (
    get_deal_data_num_json,
    get_doc_contract_data_num_json,
)


class TestTBankApi(TestCase):

    def setUp(self):
        factory = TestModelCreator()
        self.user = factory.create_user(user_type="one_c_api")

    def _deal_with_id_year_from_1c(
        self,
        id_from_1c: str = "0ФУП-1527",
        year_from_1c: str = "2024",
    ) -> BaseDealEggsModel:
        factory = TestModelCreator()
        return factory.create_base_deal(
            id_from_1c=id_from_1c,
            year_from_1c=year_from_1c,
        )

    def _get_tmp_json_single(
        self,
        date: str = "27/10/2024",
        number: str = "0ФУП-1527",
        pay_quantity: str = "34",
        inn: str = "111111111111",
        client_type: str = "buyer",
        cash: bool = False,
        doc_type: str = "payment_order_incoming",
        entity: str = "0000000000",
    ) -> dict[str, str | bool]:
        tmp_json = {
            "date": date,
            "number": number,
            "pay_quantity": pay_quantity,
            "inn": inn,
            "client_type": client_type,
            "cash": cash,
            "doc_type": doc_type,
            "entity": entity,
        }
        return tmp_json

    def _create_val_data(
        self,
        json_data: dict,
        token: str = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoicmVmcmVzaCIsImV4cCI6MTczNjc2Nzg5NiwiaWF0IjoxNzM2NjgxNDk2LCJqdGkiOiJiOTllMTRkOGQ5N2Q0OWY3OThmODJkYzc4ZWQ5ZTBkNiIsInVzZXJfaWQiOjIwfQ.RFO4RgV_FiBiSx3PqRYnLk3cz7UuFaYAweixKJffPBg",
        id_from_1c: str = "0ФУП-1527",
        year_from_1c: str = "2024",
    ) -> OrderedDict:
        val_data = OrderedDict(
            [
                ("token", token),
                ("tmp_json", json_data),
                ("id_from_1c", id_from_1c),
                ("year_from_1c", year_from_1c),
            ]
        )
        return val_data

    def _create_sync_srv(
        self,
        token: str = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoicmVmcmVzaCIsImV4cCI6MTczNjc2Nzg5NiwiaWF0IjoxNzM2NjgxNDk2LCJqdGkiOiJiOTllMTRkOGQ5N2Q0OWY3OThmODJkYzc4ZWQ5ZTBkNiIsInVzZXJfaWQiOjIwfQ.RFO4RgV_FiBiSx3PqRYnLk3cz7UuFaYAweixKJffPBg",
        id_from_1c: str = "0ФУП-1527",
        year_from_1c: str = "2024",
        tmp_json: dict | None = None,
    ) -> tuple[OneCInteractor, OrderedDict]:
        json_data = tmp_json or self._get_tmp_json_single()
        val_data = self._create_val_data(
            token=token,
            json_data=json_data,
            id_from_1c=id_from_1c,
            year_from_1c=year_from_1c,
        )
        sync_srv = OneCInteractor(
            validated_data=val_data,
            user=self.user,
        )
        return sync_srv, val_data

    def test_init(self) -> None:
        sync_srv, _ = self._create_sync_srv()
        self.assertEqual(type(sync_srv), OneCInteractor)

    def test_get_deal(self) -> None:
        deal_test = self._deal_with_id_year_from_1c()
        sync_srv, _ = self._create_sync_srv()
        deal = sync_srv._get_deal()
        self.assertEqual(type(deal), BaseDealEggsModel)
        self.assertEqual(deal_test.pk, deal.pk)

    def test_get_deal_doc(self) -> None:
        deal_test = self._deal_with_id_year_from_1c()
        sync_srv, _ = self._create_sync_srv()
        sync_srv.deal = sync_srv._get_deal()
        deal_doc = sync_srv._get_deal_doc()
        self.assertEqual(type(deal_doc), DocumentsDealEggsModel)
        self.assertEqual(deal_test.documents.pk, deal_doc.pk)

    def test_get_doc_contract(self) -> None:
        self._deal_with_id_year_from_1c()
        sync_srv, _ = self._create_sync_srv()
        sync_srv.deal = sync_srv._get_deal()
        doc_cont = get_doc_contract(
            validated_data=self._create_val_data(json_data=self._get_tmp_json_single()),
            deal=sync_srv.deal,
        )
        self.assertEqual(type(doc_cont), DocumentsContractEggsModel)

    def test_check_id_1c_ng(self) -> None:
        sync_srv, _ = self._create_sync_srv(id_from_1c="")
        self.assertRaises(OneCNumError, sync_srv._check_id_1c)

    def test_update_val_data(self) -> None:
        deal_test = self._deal_with_id_year_from_1c()
        sync_srv, val_data = self._create_sync_srv()
        sync_srv.deal = sync_srv._get_deal()
        sync_srv._update_val_data()
        self.assertEqual(
            sync_srv.validated_data["tmp_json"]["number"],
            "1527",
        )
        self.assertEqual(
            sync_srv.validated_data["tmp_json"]["from_oneC"],
            True,
        )
        self.assertEqual(
            sync_srv.validated_data["tmp_json"]["entity"],
            deal_test.entity.inn,
        )

        # + raise if dict error - DataParseError()
        # + raise if deal havent entity - DealEntityError()

    def test_check_tmp_doc_type_true(self) -> None:
        sync_srv, _ = self._create_sync_srv()
        result = sync_srv._check_tmp_doc_type_for_payments()
        self.assertTrue(result)

    def test_check_tmp_doc_type_false(self) -> None:
        sync_srv, _ = self._create_sync_srv(
            tmp_json=self._get_tmp_json_single(doc_type="UPD_incoming")
        )
        result = sync_srv._check_tmp_doc_type_for_payments()
        self.assertFalse(result)

    def test_get_hash_keys_skip(self) -> None:
        number = "1527"
        date = "30/07/2024"
        pay_quantity = "999000"
        deal_test = self._deal_with_id_year_from_1c()
        deal_test.documents.data_number_json = get_deal_data_num_json(
            deal_number=deal_test.pk,
            pay_quantity=pay_quantity,
            number=number,
            date=date,
        )
        deal_test.buyer.documents_contract.data_number_json = (
            get_doc_contract_data_num_json(
                deal_number=deal_test.pk,
                pay_quantity=pay_quantity,
                number=number,
                date=date,
            )
        )
        deal_test.documents.save()
        deal_test.buyer.documents_contract.save()
        sync_srv, _ = self._create_sync_srv(
            tmp_json=self._get_tmp_json_single(
                pay_quantity=pay_quantity,
                number=number,
                date=date,
            )
        )
        sync_srv._map_deal_and_docs()
        result = sync_srv._get_hash_keys()
        self.assertEqual(result, "skip")

    def test_get_hash_keys_list_keys(self) -> None:
        number = "1527"
        date = "30/07/2024"
        pay_quantity = "999000"
        pay_quantity_2 = "999001"
        deal_test = self._deal_with_id_year_from_1c()
        deal_test.documents.data_number_json = get_deal_data_num_json(
            deal_number=deal_test.pk,
            pay_quantity=pay_quantity_2,
            number=number,
            date=date,
        )
        deal_test.buyer.documents_contract.data_number_json = (
            get_doc_contract_data_num_json(
                deal_number=deal_test.pk,
                pay_quantity=pay_quantity_2,
                number=number,
                date=date,
            )
        )
        deal_test.documents.save()
        deal_test.buyer.documents_contract.save()
        sync_srv, _ = self._create_sync_srv(
            tmp_json=self._get_tmp_json_single(
                pay_quantity=pay_quantity,
                number=number,
                date=date,
            )
        )
        sync_srv._map_deal_and_docs()
        result = sync_srv._get_hash_keys()
        self.assertEqual(type(result), list)

    def test_start_doc_contract_finder(self) -> None:
        number = "1527"
        date = "30/07/2024"
        pay_quantity = "999000"
        pay_quantity_2 = "999001"
        deal_test = self._deal_with_id_year_from_1c()
        deal_test.documents.data_number_json = get_deal_data_num_json(
            deal_number=deal_test.pk,
            pay_quantity=pay_quantity_2,
            number=number,
            date=date,
        )
        deal_test.buyer.documents_contract.data_number_json = (
            get_doc_contract_data_num_json(
                deal_number=deal_test.pk,
                pay_quantity=pay_quantity_2,
                number=number,
                date=date,
            )
        )
        deal_test.documents.save()
        deal_test.buyer.documents_contract.save()
        sync_srv, _ = self._create_sync_srv(
            tmp_json=self._get_tmp_json_single(
                pay_quantity=pay_quantity,
                number=number,
                date=date,
            )
        )
        sync_srv._map_deal_and_docs()
        sync_srv._get_hash_keys()
        # print("-- hash keys 1 --", result_1)
        result_2 = sync_srv._start_doc_contract_finder()
        # print("-- hash keys 2 --", result_2)
        self.assertEqual(type(result_2), list)

    def test_start_deleter(self) -> None:
        number = "1527"
        date = "30/07/2024"
        pay_quantity = "999000"
        pay_quantity_2 = "999001"
        deal_test = self._deal_with_id_year_from_1c()
        deal_test.documents.data_number_json = get_deal_data_num_json(
            deal_number=deal_test.pk,
            pay_quantity=pay_quantity_2,
            number=number,
            date=date,
        )
        deal_test.buyer.documents_contract.data_number_json = (
            get_doc_contract_data_num_json(
                deal_number=deal_test.pk,
                pay_quantity=pay_quantity_2,
                number=number,
                date=date,
            )
        )
        deal_test.documents.save()
        deal_test.buyer.documents_contract.save()
        sync_srv, _ = self._create_sync_srv(
            tmp_json=self._get_tmp_json_single(
                pay_quantity=pay_quantity,
                number=number,
                date=date,
            )
        )
        sync_srv._map_deal_and_docs()
        result_1 = sync_srv._get_hash_keys()
        result_2 = sync_srv._start_doc_contract_finder()
        update_deal = BaseDealEggsModel.objects.get(pk=deal_test.pk)
        # if isinstance(update_deal.documents.data_number_json, dict):
        #     for hash in result_1:
        #         print("hash1", hash)
        #         try:
        #             if update_deal.documents.data_number_json[hash]:
        #                 self.fail()
        #         except KeyError:
        #             pass
        if isinstance(update_deal.buyer.documents_contract.data_number_json, dict):
            for hash in result_2:
                try:
                    if result := update_deal.buyer.documents_contract.data_number_json[
                        hash
                    ]:
                        print("---", result)
                except KeyError:
                    pass
