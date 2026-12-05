import csv
from io import StringIO
from fastapi import APIRouter, HTTPException, Request, UploadFile
from pydantic import ValidationError
from ..schemas import TransactionInput, TransactionResult
from ..services.fraud_service import analyze
from ..services.transaction_service import row_dict

router = APIRouter(tags=['prediction'])

@router.post('/predict', response_model=TransactionResult, status_code=201)
def predict(value: TransactionInput, request: Request):
    with request.app.state.sessions() as session:
        return row_dict(analyze(session, request.app.state.predictor, [value], 'manual')[0])

@router.post('/predict/batch', status_code=201)
def batch(file: UploadFile, request: Request):
    maximum = 2 * 1024 * 1024
    if not file.filename or not file.filename.lower().endswith('.csv'):
        raise HTTPException(422, 'Upload a .csv file')
    raw = file.file.read(maximum + 1)
    if len(raw) > maximum:
        raise HTTPException(413, 'CSV exceeds the 2 MiB size limit')
    values = []
    try:
        reader = csv.DictReader(StringIO(raw.decode('utf-8-sig')), strict=True)
        fields = set(TransactionInput.model_fields)
        if not reader.fieldnames or set(reader.fieldnames) != fields or len(reader.fieldnames) != len(fields):
            raise HTTPException(422, 'CSV headers must match the prediction fields exactly')
        for record in reader:
            if len(values) >= 100:
                raise HTTPException(422, 'Each upload allows at most 100 transactions')
            try:
                values.append(TransactionInput.model_validate(record))
            except ValidationError as error:
                raise HTTPException(422, f'CSV row {reader.line_num}: {error.errors()[0]["msg"]}') from error
    except (UnicodeError, csv.Error) as error:
        raise HTTPException(422, 'CSV must be valid UTF-8 with well-formed fields') from error
    if not values:
        raise HTTPException(422, 'CSV contains no transactions')
    with request.app.state.sessions() as session:
        rows = [row_dict(row) for row in analyze(session, request.app.state.predictor, values, 'batch')]
    flagged = sum(row['flagged'] for row in rows)
    return {'rows': rows, 'total': len(rows), 'flagged': flagged, 'rate': flagged / len(rows)}

