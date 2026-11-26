import time, logging
import httpx
from sqlalchemy import select
from app.database import Session
from app.models import Job, Resource
from app.service import classify, rate
from app.conversation import respond
from app.config import settings

def process_one():
    with Session() as db:
        job=db.scalar(select(Job).where(Job.status=='queued').order_by(Job.id).limit(1))
        if not job: return False
        job.attempts+=1; db.commit()
        try:
            if not job.reply:
                if job.message.startswith('/enviar '):
                    data=classify(job.message[8:]); db.add(Resource(title=data['title'][:250],category=data['category'],description=data['description']+'\n'+job.message[8:],submitted_by=job.user_id)); job.reply='🐾 Contribuição enviada para aprovação.'
                elif job.message.startswith('/avaliar '):
                    try:
                        _,rid,stars=job.message.split(); result=rate(db,int(rid),job.user_id,int(stars)); job.reply=f'Avaliação registrada: {result}'
                    except ValueError: job.reply='Use /avaliar ID NOTA (1 a 5).'
                else: job.reply=respond(db,job.user_id,job.message)
                db.commit()
            if job.channel=='whatsapp':
                r=httpx.post(f'https://graph.facebook.com/{settings.whatsapp_api_version}/{settings.whatsapp_phone_id}/messages',headers={'Authorization':'Bearer '+settings.whatsapp_token},json={'messaging_product':'whatsapp','to':job.user_id,'type':'text','text':{'body':job.reply[:4000]}},timeout=20); r.raise_for_status()
            job.status='done'; db.commit()
        except Exception:
            logging.exception('Job %s failed',job.id); db.rollback(); job.status='failed' if job.attempts>=3 else 'queued'; db.commit(); time.sleep(2)
        return True

if __name__=='__main__':
    while True:
        try:
            if not process_one(): time.sleep(1)
        except Exception:
            logging.exception('Worker unavailable'); time.sleep(5)
