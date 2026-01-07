import json

import os

import pandas as pd
import numpy as np

from product_eggs.models.base_client import BuyerCardEggs, LogicCardEggs, SellerCardEggs
from product_eggs.models.documents import DocumentsContractEggsModel
from product_eggs.models.entity import EntityEggs
from product_eggs.models.requisites import RequisitesEggs

df = pd.read_excel('edited_exel.xlsx')
df = df.replace({np.nan: None})


def format_value(x):
    return "{:05.2f}".format(round(float(x), 2))


def exel_to_psql():
    with_out_inn = []
    excepts = []

    for contragent in df.values[6:]:
        split = contragent[0].split(",")
        name = split[0]
        inn = split[1].replace(' ', '')
        kpp = split[2].replace(' ', '')
        reg_date = split[3]
        buyer = split[4].replace(' ', '')
        seller = split[5].replace(' ', '')
        logic = split[6].replace(' ', '')
        addr_type = contragent[5]
        addr = contragent[6]
        country = contragent[7]
        region = contragent[8]
        city = contragent[9]
        email = contragent[10]
        site = contragent[11]
        phone2 = contragent[12]
        phone_with_out_code = contragent[13]

        try:
            if inn and name:
                try:
                    cur_req = RequisitesEggs.objects.update_or_create(
                        inn=inn,
                        name=name,
                        kpp=kpp,
                        register_date=reg_date,
                        country=country,
                        region=region,
                        city=city,
                        email=email,
                        site=site,
                        phone2=phone2,
                        phone_with_out_code=phone_with_out_code,
                    )
                except Exception as e:
                    excepts.append(
                        (len(contragent[0].split(",")[1].replace(' ', '')), e))

                try:
                    cur_req = RequisitesEggs.objects.filter(inn=inn)
                    match addr_type:
                        case 'Фактический адрес':
                            cur_req.update(physical_address=addr)
                        case 'Почтовый адрес':
                            cur_req.update(mail_address=addr)
                        case 'Юридический адрес':
                            cur_req.update(legal_address=addr)
                        case 'Телефон':
                            cur_req.update(phone=addr)
                        case 'Электронная почта':
                            cur_req.update(email2=addr)
                        case _:
                            excepts.append(addr_type)
                except Exception as e:
                    excepts.append(
                        (len(contragent[0].split(",")[1].replace(' ', '')), e))

                if buyer == 'Да':
                    try:
                        cur_req = RequisitesEggs.objects.get(inn=inn)
                        documents_contract = DocumentsContractEggsModel.objects.create()
                        current_buyer = BuyerCardEggs.objects.create(
                            inn=inn,
                            requisites=cur_req,
                            manager=None,
                            documents_contract=documents_contract
                        )
                        current_buyer.save()
                    except Exception as e:
                        excepts.append(
                            (len(contragent[0].split(",")[1].replace(' ', '')), e))

                if seller == 'Да':
                    try:
                        cur_req = RequisitesEggs.objects.get(inn=inn)
                        documents_contract = DocumentsContractEggsModel.objects.create()
                        current_seller = SellerCardEggs.objects.create(
                            inn=inn,
                            requisites=cur_req,
                            manager=None,
                            documents_contract=documents_contract
                        )
                        current_seller.save()
                    except Exception as e:
                        excepts.append(
                            (len(contragent[0].split(",")[1].replace(' ', '')), e))

                if logic == 'Да':
                    try:
                        cur_req = RequisitesEggs.objects.get(inn=inn)
                        documents_contract = DocumentsContractEggsModel.objects.create()
                        current_logic = LogicCardEggs.objects.create(
                            inn=inn,
                            requisites=cur_req,
                            manager=None,
                            documents_contract=documents_contract
                        )
                        current_logic.save()
                    except Exception as e:
                        excepts.append(
                            (len(contragent[0].split(",")[1].replace(' ', '')), e))

            else:
                with_out_inn.append(contragent)

        except Exception as e:
            excepts.append(
                (len(contragent[0].split(",")[1].replace(' ', '')), e))

    with open('exel_merge_logs_no_inn.txt', 'w') as file:
        for item in with_out_inn:
            file.write(str(item) + '\n')

    with open('exel_merge_logs_errors.txt', 'w') as file:
        for item in excepts:
            file.write(str(item) + '\n')

    create_entitys()


def create_entitys() -> None:
    parse_data = []
    entitys = os.environ.get('ENTITYS')

    if isinstance(entitys, str):
        for entity in entitys.split('|'):
            parse_data.append(json.loads(entity))

    for entity_data in parse_data:
        new_ent = EntityEggs.objects.create(**entity_data)
        new_ent.save()
