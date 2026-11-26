import makeWASocket, {useMultiFileAuthState, DisconnectReason} from '@whiskeysockets/baileys';
import qr from 'qrcode-terminal';
const base=process.env.BYTE_API_URL || 'http://api:8000';
const headers={'Authorization':`Bearer ${process.env.ADMIN_TOKEN}`,'Content-Type':'application/json'};
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
let queue=Promise.resolve();
async function request(path,body){const r=await fetch(base+path,{headers,...(body?{method:'POST',body:JSON.stringify(body)}:{})});if(!r.ok)throw Error(`API ${r.status}`);return r.json();}
async function start(){
 const {state,saveCreds}=await useMultiFileAuthState('/data/session');
 const sock=makeWASocket({auth:state});
 sock.ev.on('creds.update',saveCreds);
 sock.ev.on('connection.update',({connection,qr:code,lastDisconnect})=>{if(code)qr.generate(code,{small:true});if(connection==='close'&&lastDisconnect?.error?.output?.statusCode!==DisconnectReason.loggedOut)setTimeout(()=>start().catch(console.error),5000);});
 sock.ev.on('messages.upsert',({messages,type})=>{if(type!=='notify')return;for(const m of messages)queue=queue.then(async()=>{
 const jid=m.key.remoteJid;if(m.key.fromMe||!jid||!m.key.id)return;
 const group=jid.endsWith('@g.us');const sender=group?m.key.participant:jid;
 if(!sender||!/^\d+@s\.whatsapp\.net$/.test(sender))return;
 let text=m.message?.conversation||m.message?.extendedTextMessage?.text;if(!text)return;
 if(group){if(!/^\s*byte[,:! ]/i.test(text))return;text=text.replace(/^\s*byte[,:! ]+/i,'');if(!text)return;}
 const {job_id}=await request('/gateway/messages',{external_id:jid+':'+m.key.id,user_id:sender.split('@')[0],text:text.slice(0,4000)});
 for(let i=0;i<90;i++){const job=await request('/admin/jobs/'+job_id);if(job.status==='failed')return;if(job.status==='done'){await sock.sendMessage(group?sender:jid,{text:job.reply});return;}await sleep(1000);}
 }).catch(e=>console.error(e.message));});
}
start().catch(console.error);
