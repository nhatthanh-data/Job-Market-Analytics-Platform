from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
import json
from datetime import datetime
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import requests
import time
from pathlib import Path
import random
from logs.logger_config import my_logger

logger=my_logger(__name__)

project_root=Path(__file__).resolve().parent.parent.parent
date_str=datetime.now().strftime('%d-%m-%Y')
file_data=f'careerviet_raw_{date_str}.jsonl'
file_data_path=project_root/'data'/'raw'/'careerviet'/file_data

@retry(
    stop=stop_after_attempt(4),
    wait=wait_exponential(multiplier=1, min=2, max=20),
    retry=retry_if_exception_type(requests.RequestException),
    reraise=True

)

def connection(session, link):
    response=session.get(link, timeout=5)
    response.raise_for_status()
    return response

def take_cookies():
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=False)
        context=browser.new_context(
           user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/156.0.0.0 Safari/537.36',
           viewport={'width':1920, 'height': 1080},
           locale='vi-VN'
        )
        page=context.new_page()
        page.goto('https://careerviet.vn/viec-lam/tat-ca-viec-lam-vi.html')
        time.sleep(3)
        cookies=context.cookies()
        browser.close()

    session=requests.session()
    session.cookies.update({i['name']:i['value'] for i in cookies})
    session.headers.update({
        'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/156.0.0.0 Safari/537.36',
        'Accept':'text/html,application/xhtml+xml,application/xml;q=0.9,image/jxl,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
        'Accept-Language':'vi-VN,vi;q=0.9,fr-FR;q=0.8,fr;q=0.7,en-US;q=0.6,en;q=0.5',
        'Referer':'https://www.google.com/'
    })

    return session

def save_file(files):
    with open(file_data_path, 'a', encoding='utf-8') as f:
        for i in files:
            f.write(json.dumps(i, ensure_ascii=False)+'\n')

def take_jobs_list(session):
    jobs_list=[]
    job_today=datetime.now().date()
    i=1
    condition=True
    while condition:
        url=f'https://careerviet.vn/viec-lam/tat-ca-viec-lam-sortdv-trang-{i}-vi.html'
        data=connection(session, url)
        soup=BeautifulSoup(data.text, 'html.parser')
        j_list=soup.select('.figcaption')
        if not j_list:
            break
        for index, jobs in enumerate(j_list, start=1):
            try:
                job_date=jobs.select_one('.time .mdi.mdi-calendar ~ time').text
                times=datetime.strptime(job_date, '%d-%m-%Y').date()
                if job_today==times:
                    jobs={'id':jobs.select_one('.job_link').get('data-id'),
                        'vi_tri_tuyen_dung':jobs.select_one('.job_link').get('title'),
                        'cong_ty':jobs.select_one('.company-name').get('title'),
                        'dia_diem':jobs.select_one('.location, .location.has-multi-locations').get('title'),
                        'luong':jobs.select_one('.salary').text.strip(),
                        'ngay_cap_nhat':jobs.select_one('.time .mdi.mdi-calendar ~ time').text.strip(),
                        'linh_vuc':[j.text.strip() for j in jobs.select('.welfare li')]}
                    jobs_list.append(jobs)
                else:
                    condition=False
                    break
            except Exception:
                logger.error(f'Lỗi khi cào job {index} của trang {i}')
                continue

            if len(jobs_list)>=100:
                save_file(jobs_list)
                jobs_list.clear()
        
        i+=1
        time.sleep(random.uniform(2, 5))

    if jobs_list:
        save_file(jobs_list)
        jobs_list.clear()

def extract_careerviet():
    session = take_cookies()
    take_jobs_list(session)
