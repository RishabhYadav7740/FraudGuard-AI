import numpy as np
import pandas as pd

FIELDS = ['step', 'type', 'amount', 'oldbalanceOrg', 'oldbalanceDest']
TYPES = ['CASH_IN', 'CASH_OUT', 'DEBIT', 'PAYMENT', 'TRANSFER']
LABELS = {
    'step': 'Elapsed simulation hour',
    'type': 'Transaction type',
    'amount': 'Amount',
    'oldbalanceOrg': 'Sender balance before transfer',
    'oldbalanceDest': 'Receiver balance before transfer',
    'amount_to_balance': 'Amount relative to sender balance',
    'remaining_balance': 'Sender balance less amount',
    'hour_sin': 'Hour of day (sine)',
    'hour_cos': 'Hour of day (cosine)',
}

def engineer(frame: pd.DataFrame) -> pd.DataFrame:
    result = frame.loc[:, FIELDS].copy()
    result['amount_to_balance'] = result.amount / result.oldbalanceOrg.clip(lower=1)
    result['remaining_balance'] = result.oldbalanceOrg - result.amount
    radians = (result.pop('step') % 24) * np.pi / 12
    result['hour_sin'] = np.sin(radians)
    result['hour_cos'] = np.cos(radians)
    return result

