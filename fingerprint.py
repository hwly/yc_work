import hashlib
import random
import time
import requests


def generate_fingerprint(visitor_id: str, url_path: str) -> str:
    n = 1
    i = int(time.time() * 1000)
    a = visitor_id
    o = random.randint(100000, 999999)
    sign_str = f"{n}|{i}|{a}|{o}|"
    r = hashlib.md5(sign_str.encode()).hexdigest()
    return f"{n}|{i}|{a}|{o}|{r}|{url_path}"


if __name__ == "__main__":
    visitor_id = "6a3283197e2a1c11fb9e3f5ae26410d0"
    url_path = "/mhback/api/cTenderNoticeController/noticeListAll"

    fingerprint = generate_fingerprint(visitor_id, url_path)
    print(f"x-fingerprint-id: {fingerprint}")

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/147.0.0.0 Safari/537.36",
        "X-Fingerprint-ID": fingerprint,
        "Accept": "application/json, text/plain, */*",
    }

    resp = requests.get(f"https://www.lntb.gov.cn{url_path}", headers=headers)
    print(f"status: {resp.status_code}")
    print(resp.json())
