from random import choice

from pydantic import ValidationError

from ..schemas import TransactionInput


def prepare_pool(records):
    valid = []
    for record in records:
        try:
            valid.append(TransactionInput.model_validate(record).model_dump())
        except ValidationError:
            continue
    if not valid:
        raise ValueError('The simulation pool contains no valid transactions')
    return valid


def sample(pool):
    return TransactionInput.model_validate(choice(pool))