from dataclasses import dataclass


@dataclass(slots=True, frozen=True)
class PenaltyBuyerData:
    """ """

    text: str
    email: str
    contract_data: str
    deal_data: str
    # entity_name: str

    def __getitem__(self, item):
        return getattr(self, item)
