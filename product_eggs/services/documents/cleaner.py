import json


def clean_jsonfield(data: dict[str, dict]) -> dict[str, dict]:
    """
    Очистка JSONField, оставляя только последний элемент для каждого уникального value.

    Args:
        data (dict): Исходный словарь JSONField.

    Returns:
        dict: Очищенный словарь.
    """
    seen_values = {}
    cleaned_data = {}

    for key, value in data.items():
        value_str = json.dumps(value, sort_keys=True)
        seen_values[value_str] = key

    for value_str, key in seen_values.items():
        cleaned_data[key] = json.loads(value_str)

    return cleaned_data
