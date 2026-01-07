from dataclasses import dataclass


@dataclass(slots=True)
class PersonalAreaData:
    """
    """
    cur_balance: float
    period_comp_deals_balance: float
    period_in_work_deals_balance: float
    update_wage_book: dict[str, dict] | None = None

    def __getitem__(self, item):
        return getattr(self, item)
