import re


def validate_product_payload(data: dict) -> tuple[bool, dict]:
    errors = {}
    name = data.get('name')
    price = data.get('price')
    if not name or not isinstance(name, str) or len(name) < 2:
        errors['name'] = 'Name is required and must be at least 2 characters.'
    try:
        price = float(price)
        if price < 0:
            errors['price'] = 'Price must be non-negative.'
    except Exception:
        errors['price'] = 'Price must be a number.'
    return (len(errors) == 0, errors)


def sanitize_string(s: str) -> str:
    if not isinstance(s, str):
        return s
    # basic sanitization: remove control chars
    return re.sub(r'[\x00-\x1f\x7f]', '', s)
