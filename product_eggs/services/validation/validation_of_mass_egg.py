import logging
from collections import OrderedDict

from product_eggs.services.validationerror import custom_error

logger = logging.getLogger("debug_log")


class ValidationMassEggs:
    """
    Валидирует суммарный вес продукции яиц к одной фуре.
    """

    CB_CATS = ["cB_white", "cB_cream", "cB_brown"]
    STANDART_CATEGORIES = (
        "c1_white",
        "c1_cream",
        "c1_brown",
        "c2_white",
        "c2_cream",
        "c2_brown",
        "c3_white",
        "c3_cream",
        "c3_brown",
        "dirt",
    )
    C0_CATEGORIES = (
        "c0_white",
        "c0_cream",
        "c0_brown",
    )
    # C1_CATEGORIES = (
    #     'c1_white', 'c2_cream', 'c3_brown',
    # )
    EGGS_CATEGORY_MASS_MEANING = {
        "cB_white": 85,
        "cB_cream": 85,
        "cB_brown": 85,
        "c0_white": 75,
        "c0_cream": 75,
        "c0_brown": 75,
        "c1_white": 65,
        "c1_cream": 65,
        "c1_brown": 65,
        "c2_white": 55,
        "c2_cream": 55,
        "c2_brown": 55,
        "c3_white": 45,
        "c3_cream": 45,
        "c3_brown": 45,
        "dirt": 65,
    }
    MAXIMUM_WEIGHT_ONE_TRUCK = 19656000
    ONE_BOX_STANDART = 360
    ONE_BOX_NEW = 100

    def __init__(self, validated_data: OrderedDict | dict):
        self.validated_data = validated_data
        self._mass_hash_map = dict()
        self._quantity_hash_map = dict()

    def start_validate_mass(self):
        self.search_eggs_and_fill_hash_maps()
        # self.check_for_maximum_mass_in_one_truck()
        self.check_for_capacity_in_boxes()

    def search_eggs_and_fill_hash_maps(self):
        """
        Парсит входящие данные.
        """
        for egg in self.validated_data:
            if egg in self.EGGS_CATEGORY_MASS_MEANING.keys():
                if self.validated_data[egg]:
                    mass = (
                        self.validated_data[egg] * self.EGGS_CATEGORY_MASS_MEANING[egg]
                    )
                    self._mass_hash_map[egg] = mass
                    self._quantity_hash_map[egg] = self.validated_data[egg]

    def check_for_maximum_mass_in_one_truck(self):  # TODO
        """
        Сравнивает общую массу с допустимой.
        """
        if sum(self._mass_hash_map.values()) > self.MAXIMUM_WEIGHT_ONE_TRUCK:
            raise custom_error(
                f"Суммарный вес продукции: {sum(self._mass_hash_map.values())}, "
                + f"превышает допустимый для перевозки: {self.MAXIMUM_WEIGHT_ONE_TRUCK}",
                402,
            )

    def check_for_capacity_in_boxes(self):
        """
        Проверяет количество кратности коробкам исходя из категории.
        """

        for cat, quantity in self._quantity_hash_map.items():
            if cat in self.CB_CATS:
                continue
            elif cat in self.C0_CATEGORIES:
                try:
                    box_size = self.validated_data["c0_box_size"]
                except KeyError:
                    raise custom_error(
                        "Box size error for c0 cat",
                        433,
                    )
                if box_size == 1:
                    continue
                else:
                    if quantity % (box_size * 10):
                        raise custom_error(
                            f"Указанное количество: {quantity}шт. - не кратно коробке для категории с0: {box_size} дес.",
                            402,
                        )
            elif cat in self.STANDART_CATEGORIES:
                try:
                    box_size = self.validated_data["c1_box_size"]
                except KeyError:
                    raise custom_error(
                        "Box size error for c1 cat",
                        433,
                    )
                if box_size == 1:
                    continue
                else:
                    if quantity % (box_size * 10):
                        raise custom_error(
                            f"Указанное количество: {quantity}шт. - не кратно коробке для категории с1: {box_size} дес.",
                            402,
                        )
