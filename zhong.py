import time

import requests
import tls_client

session = tls_client.Session(client_identifier="chrome_106")


def get_proxy():
    for i in range(10):
        try:
            req = requests.get('http://172.18.255.7:8081/crawler/proxy_pin_zan/')
            return {'http': f'http://{req.text}',
                    'https': f'http://{req.text}'}
        except Exception as e:
            print()
    return {}


headers = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
    "Accept-Language": "zh-CN,zh;q=0.9",
    "Cache-Control": "no-cache",
    "Connection": "keep-alive",
    "Content-Type": "application/x-www-form-urlencoded",
    "Origin": "https://www.tmsf.com",
    "Pragma": "no-cache",
    "Referer": "https://www.tmsf.com/",
    "Sec-Fetch-Dest": "document",
    "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-Site": "same-origin",
    "Sec-Fetch-User": "?1",
    "Upgrade-Insecure-Requests": "1",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36",
    "sec-ch-ua": "\"Chromium\";v=\"140\", \"Not=A?Brand\";v=\"24\", \"Google Chrome\";v=\"140\"",
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": "\"Windows\""
}
cookies = {
    "acw_sc__v3": "68d0b64df37d911e3f0f3d1adb1e2b116e60f7e9",
}
url = "https://www.tmsf.com/newhouse/OpenReport_shownew.htm"
for i in range(1, 17777):
    data = {
        "searchByName": "",
        "searchByPreSellNo": "",
        "searchByArea": "",
        "searchByCompany": "",
        "districtid": "",
        "searchoption": "",
        "searchtype": "1",
        "searchkeyword": "",
        "page": '3'
    }
    proxy_ = get_proxy()
    response = session.post(url, headers=headers, cookies=cookies, data=data)
    time.sleep(0.5)
    if response.status_code == 200:
        print(f'当前抓取第{i}页')
    else:
        print()
    if '请进行验证' in response.text:
        print(i)
        break
