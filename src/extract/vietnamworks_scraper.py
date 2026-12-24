import requests
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
import json
from pathlib import Path
from datetime import datetime
import time 
from logs.logger_config import my_logger

logger=my_logger(__name__)

project_root=Path(__file__).resolve().parent.parent.parent
date_str=datetime.now().strftime('%d-%m-%Y')
file_data=f'vietnamworks_raw_{date_str}.json'
file_data_path=project_root/'data'/'raw'/'vietnamworks'/file_data

@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=2, max=10),
    retry=retry_if_exception_type(requests.RequestException),
    reraise=True
)

def api_connection():
    job_list_today=[]
    url='https://ms.vietnamworks.com/job-search/v1.0/search'
    job_today=datetime.now().date()
    page=0
    while True:
        payload = {
            "userId": 0,
            "query": "",
            "filter": [],
            "ranges": [],
            "order": [
                {
                    "field": "approvedOn",
                    "value": "desc"
                }
            ],
            "hitsPerPage": 50,
            "page": page,
            "retrieveFields": [
                "address",
                "benefits",
                "jobTitle",
                "salaryMax",
                "isSalaryVisible",
                "jobLevelVI",
                "isShowLogo",
                "salaryMin",
                "companyLogo",
                "userId",
                "jobLevel",
                "jobLevelId",
                "jobId",
                "jobUrl",
                "companyId",
                "approvedOn",
                "isAnonymous",
                "alias",
                "expiredOn",
                "industries",
                "industriesV3",
                "workingLocations",
                "services",
                "companyName",
                "salary",
                "onlineOn",
                "onlineOnText",
                "simpleServices",
                "visibilityDisplay",
                "isShowLogoInSearch",
                "priorityOrder",
                "skills",
                "profilePublishedSiteMask",
                "jobDescription",
                "jobRequirement",
                "prettySalary",
                "requiredCoverLetter",
                "languageSelectedVI",
                "languageSelected",
                "languageSelectedId",
                "typeWorkingId",
                "createdOn",
                "isAdrLiteJob",
                "applicantSignal",
                "numOfApplications",
                "numberOfRecruits",
                "exposureStatus",
                "isTopPriorityV4",
                "topPriorityType"
            ],
            "summaryVersion": "",
            "variants": "test",
            "variants_v2": "test",
            "variants_v4": "test-2-allocation-v4"
        }
        response=requests.post(url, json=payload, timeout=5)
        response.raise_for_status()

        data=response.json()
        condition=False
        job_data=data.get('data',[])
        for job in job_data:
            approved_on=job.get('approvedOn')
            job_date=datetime.fromisoformat(approved_on).date()
            if job_today==job_date:
                job_list_today.append(job)
            else:
                condition=True
                break
        if condition:
            logger.info(f'Tổng số trang đã cào {page+1}')
            logger.info(f'Tổng số công việc hôm nay {len(job_list_today)}')
            break
        page+=1
        time.sleep(3)

    return job_list_today
        

def extract_vietnamworks():
    try:
        data=api_connection()
        with open(file_data_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
    except Exception as e:
        logger.critical(f'Sau 3 lần thử vẫn lỗi {e}')
        raise
