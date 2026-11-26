from app.random_content import random_reply, is_random_request
from app.conversation import respond
from app.database import Base
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

def test_random():
    assert is_random_request('me conta uma curiosidade')
    assert not is_random_request('quero provas de si')
    assert 'BYTE RANDOM' in random_reply('/random hardware')
    assert 'Resposta:' in random_reply('/desafio')

def test_random_conversation():
    e=create_engine('sqlite://'); Base.metadata.create_all(e)
    with Session(e) as db:
        for text in ('oi','1','3','2'): respond(db,'a',text)
        assert '/random' in respond(db,'a','/menu')
        assert 'BYTE RANDOM' in respond(db,'a','me conta uma curiosidade')
