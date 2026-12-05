from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

def session_factory(url):
    sqlite = url.startswith('sqlite:')
    engine = create_engine(url, connect_args={'check_same_thread': False} if sqlite else {}, pool_pre_ping=True)
    if sqlite:
        @event.listens_for(engine, 'connect')
        def configure(connection, _):
            connection.execute('PRAGMA foreign_keys=ON')
            connection.execute('PRAGMA busy_timeout=10000')
            connection.execute('PRAGMA journal_mode=WAL')
    return engine, sessionmaker(engine, expire_on_commit=False)

