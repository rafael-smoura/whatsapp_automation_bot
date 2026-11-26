"""Local Chrome adapter. Only replies to identifiable private chats."""
import os, re, time, logging
from pathlib import Path
import httpx
from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
load_dotenv()
logging.basicConfig(level=logging.INFO)
api=os.getenv('BYTE_API_URL','http://localhost:8000')
client=httpx.Client(base_url=api,headers={'Authorization':'Bearer '+os.environ['ADMIN_TOKEN']},timeout=20)

def process(driver):
    badges=driver.find_elements(By.CLASS_NAME,'_ahlk')
    if not badges: return
    ActionChains(driver).move_to_element_with_offset(badges[-1],0,-20).click().perform()
    time.sleep(1.5)
    rows=driver.find_elements(By.CSS_SELECTOR,'#main .message-in')
    for row in rows[-1:]:
        nodes=row.find_elements(By.XPATH,'ancestor-or-self::*[@data-id][1]')
        if not nodes: continue
        mid=nodes[0].get_attribute('data-id') or ''
        match=re.match(r'false_(\d+)@c\.us_',mid)
        if not match: continue # never infer phone from display name
        text='\n'.join(x.text for x in row.find_elements(By.CSS_SELECTOR,'span.selectable-text')).strip()
        if not text: continue
        r=client.post('/gateway/messages',json={'external_id':mid,'user_id':match[1],'text':text[:4000]}); r.raise_for_status()
        jid=r.json()['job_id']
        for _ in range(90):
            r=client.get(f'/admin/jobs/{jid}'); r.raise_for_status(); job=r.json()
            if job['status']=='failed': raise RuntimeError('Job failed')
            if job['status']=='done': break
            time.sleep(1)
        else: raise TimeoutError('Job pending')
        # Verify the chat still contains the original message before sending.
        if not any(x.get_attribute('data-id')==mid for x in driver.find_elements(By.CSS_SELECTOR,'#main [data-id]')): return
        box=driver.find_element(By.XPATH,'//*[@id="main"]//footer//div[@contenteditable="true"]')
        box.click()
        for i,line in enumerate(job['reply'].splitlines()):
            if i: box.send_keys(Keys.SHIFT,Keys.ENTER)
            box.send_keys(line)
        box.send_keys(Keys.ENTER)
    ActionChains(driver).send_keys(Keys.ESCAPE).perform()

def main():
    options=webdriver.ChromeOptions(); options.add_argument('--user-data-dir='+str(Path('storage/whatsapp_session').resolve()))
    driver=webdriver.Chrome(options=options); driver.get('https://web.whatsapp.com/')
    try:
        while True:
            try: process(driver)
            except Exception: logging.exception('Gateway error')
            time.sleep(2)
    finally: driver.quit()
if __name__=='__main__': main()
