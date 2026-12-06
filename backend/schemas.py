from datetime import date
from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator

TXType = Literal['CASH_IN','CASH_OUT','DEBIT','PAYMENT','TRANSFER']
Risk = Literal['low','medium','high']
Status = Literal['pending','under review','resolved']
Money = Annotated[float, Field(ge=0, le=1e12, allow_inf_nan=False)]

class TransactionInput(BaseModel):
    model_config = ConfigDict(extra='forbid')
    step: int = Field(ge=1, le=10_000_000)
    type: TXType
    amount: Annotated[float, Field(gt=0, le=1e12, allow_inf_nan=False)]
    oldbalanceOrg: Money
    oldbalanceDest: Money

class AlertUpdate(BaseModel):
    status: Status

class Filters(BaseModel):
    start: date | None = None
    end: date | None = None
    type: TXType | None = None
    risk: Risk | None = None
    source: Literal['manual', 'batch', 'simulation'] | None = None
    search: str | None = Field(default=None, max_length=30)
    offset: int = Field(default=0, ge=0)
    limit: int = Field(default=25, ge=1, le=250)
    sort: Literal['newest','oldest','amount','risk'] = 'newest'

    @model_validator(mode='after')
    def chronological(self):
        if self.start and self.end and self.start > self.end:
            raise ValueError('End date must be on or after start date')
        return self

class Contribution(BaseModel):
    feature: str
    contribution: float

class TransactionResult(BaseModel):
    id: int
    prediction_id: int
    timestamp: str
    amount: float
    type: TXType
    score: float
    flagged: bool
    risk: Risk
    source: str
    model_version: str
    inputs: TransactionInput
    explanation: list[Contribution]
