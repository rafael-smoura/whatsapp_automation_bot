import hmac, hashlib, json, uuid
from fastapi import FastAPI, Depends, HTTPException, Header, Request
from pydantic import BaseModel, Field, HttpUrl
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from app.database import Session
from app.models import Resource, Job
from app.service import CATEGORIES, COURSES, search, rate
from app.config import settings
app=FastAPI(title='BYTE CIN')
def db_session():
    with Session() as db: yield db

def admin(authorization: str = Header(default='')):
    if not settings.admin_token or not hmac.compare_digest(authorization,'Bearer '+settings.admin_token): raise HTTPException(401)

class Message(BaseModel):
    text: str = Field(min_length=1,max_length=4000)
    user_id: str = Field(min_length=1,max_length=100)
class Submission(BaseModel):
    title: str = Field(min_length=1,max_length=250)
    category: str
    description: str = Field(default='',max_length=5000)
    url: HttpUrl | None = None
    courses: list[str] = Field(default_factory=list)
    user_id: str = Field(max_length=100)
class Rating(BaseModel):
    user_id: str = Field(max_length=100)
    stars: int = Field(ge=1,le=5)

def enqueue(db,external,user,text,channel):
    job=Job(external_id=external,user_id=user,message=text,channel=channel)
    db.add(job)
    try: db.commit()
    except IntegrityError:
        db.rollback(); job=db.scalar(select(Job).where(Job.external_id==external))
        if not job: raise
    return job.id

@app.get('/health')
def health(): return {'status':'ok'}
@app.get('/catalog')
def catalog(q:str='',category:str|None=None,db=Depends(db_session)):
    return search(db,q,category)
@app.post('/demo/messages',dependencies=[Depends(admin)],status_code=202)
def message(body:Message,db=Depends(db_session)):
    return {'job_id':enqueue(db,str(uuid.uuid4()),body.user_id,body.text,'demo')}
@app.get('/admin/jobs/{job_id}',dependencies=[Depends(admin)])
def job_status(job_id:int,db=Depends(db_session)):
    job=db.get(Job,job_id)
    if not job: raise HTTPException(404)
    return job
@app.post('/admin/submissions',dependencies=[Depends(admin)])
def submit(body:Submission,db=Depends(db_session)):
    if body.category not in CATEGORIES or not set(body.courses)<=set(COURSES): raise HTTPException(422,'Categoria ou curso inválido')
    row=Resource(title=body.title,category=body.category,description=body.description,url=str(body.url or ''),courses=body.courses,submitted_by=body.user_id)
    db.add(row); db.commit(); return row
@app.get('/admin/submissions',dependencies=[Depends(admin)])
def pending(db=Depends(db_session)):
    return db.scalars(select(Resource).where(Resource.status=='pending')).all()
@app.post('/admin/submissions/{resource_id}/{decision}',dependencies=[Depends(admin)])
def decide(resource_id:int,decision:str,db=Depends(db_session)):
    row=db.get(Resource,resource_id)
    if not row: raise HTTPException(404)
    if decision not in ('approved','rejected'): raise HTTPException(422)
    row.status=decision; db.commit(); return row
@app.post('/admin/resources/{resource_id}/rating',dependencies=[Depends(admin)])
def rating(resource_id:int,body:Rating,db=Depends(db_session)):
    try: return rate(db,resource_id,body.user_id,body.stars)
    except ValueError as e: raise HTTPException(400,str(e))
@app.get('/webhook')
def verify(request:Request):
    from fastapi.responses import PlainTextResponse
    q=request.query_params
    if settings.whatsapp_verify_token and q.get('hub.mode')=='subscribe' and hmac.compare_digest(q.get('hub.verify_token',''),settings.whatsapp_verify_token): return PlainTextResponse(q.get('hub.challenge',''))
    raise HTTPException(403)
@app.post('/webhook')
async def webhook(request:Request,db=Depends(db_session)):
    if settings.whatsapp_provider != 'meta': raise HTTPException(409)
    raw=await request.body()
    expected='sha256='+hmac.new(settings.whatsapp_app_secret.encode(),raw,hashlib.sha256).hexdigest()
    if not settings.whatsapp_app_secret or not hmac.compare_digest(request.headers.get('x-hub-signature-256',''),expected): raise HTTPException(403)
    for entry in json.loads(raw).get('entry',[]):
        for change in entry.get('changes',[]):
            for msg in change.get('value',{}).get('messages',[]):
                if msg.get('type')=='text' and not msg.get('group_id'):
                    enqueue(db,msg['id'],msg['from'],msg['text']['body'][:4000],'whatsapp')
    return {'ok':True}

@app.get('/community')
def community(db=Depends(db_session)):
    from app.conversation import stats
    return stats(db)

class GatewayMessage(Message):
    external_id: str = Field(min_length=1,max_length=190)
    destination: str = Field(default='',max_length=100)

@app.post('/gateway/messages',dependencies=[Depends(admin)],status_code=202)
def gateway_message(body:GatewayMessage,db=Depends(db_session)):
    if settings.whatsapp_provider not in ('selenium','baileys'): raise HTTPException(409)
    return {'job_id':enqueue(db,settings.whatsapp_provider+':'+body.external_id,body.user_id,body.text,'demo')}
