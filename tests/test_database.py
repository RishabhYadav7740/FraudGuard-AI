from backend.database import session_factory
from backend.models import Base, Transaction, Prediction, Alert

def test_restart_persists_relationships(tmp_path):
    url=f'sqlite:///{(tmp_path / "db.sqlite").as_posix()}'
    engine,sessions=session_factory(url)
    Base.metadata.create_all(engine)
    with sessions.begin() as session:
        row=Transaction(amount=10,type='TRANSFER',source='test',inputs={})
        row.prediction=Prediction(score=.9,flagged=True,risk='high',model_version='test',explanation=[])
        row.prediction.alert=Alert()
        session.add(row)
        session.flush()
        key=row.id
    engine.dispose()
    engine,sessions=session_factory(url)
    with sessions() as session:
        assert session.get(Transaction,key).prediction.alert.status == 'pending'
    engine.dispose()

