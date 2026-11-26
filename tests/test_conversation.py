from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from app.database import Base
from app.conversation import respond, stats, level

def test_registration():
    e=create_engine('sqlite://'); Base.metadata.create_all(e)
    with Session(e) as db:
        assert 'prefere' in respond(db,'a','oi')
        respond(db,'a','1'); respond(db,'a','3')
        assert 'Cadastro concluído' in respond(db,'a','2')
        db.commit()
        assert stats(db)['courses']['SI']==1
        assert '25' in respond(db,'a','/xp')
        assert stats(db)['total']==1
        assert level(300)==3
