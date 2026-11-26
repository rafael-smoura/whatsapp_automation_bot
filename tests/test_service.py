from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from app.database import Base
from app.models import Resource
from app.service import rate,search

def test_archive():
    engine=create_engine('sqlite://'); Base.metadata.create_all(engine)
    with Session(engine) as db:
        row=Resource(title='Teste',category='provas',submitted_by='a',status='approved'); db.add(row); db.commit(); rid=row.id
        for i in range(6): result=rate(db,rid,str(i),2)
        assert result['status']=='archived'
        assert not search(db)
