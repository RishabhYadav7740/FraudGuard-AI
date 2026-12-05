from random import choice
from ..schemas import TransactionInput

def sample(pool):
    return TransactionInput.model_validate(choice(pool))

