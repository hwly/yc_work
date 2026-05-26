import requests


headers = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7",
    "Accept-Language": "zh-CN,zh;q=0.9",
    "Cache-Control": "no-cache",
    "Connection": "keep-alive",
    "Pragma": "no-cache",
    "Referer": "https://e.sinochemitc.com/cms/channel/ywgg1qb/index.htm",
    "Sec-Fetch-Dest": "document",
    "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-Site": "same-origin",
    "Sec-Fetch-User": "?1",
    "Upgrade-Insecure-Requests": "1",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36",
    "sec-ch-ua": "\"Chromium\";v=\"146\", \"Not-A.Brand\";v=\"24\", \"Google Chrome\";v=\"146\"",
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": "\"Windows\""
}
cookies = {
    "acw_tc": "2760827a17743166318114115ebbadcc841e802100a65ee40740c1fb15dbf0",
    "JSESSIONID": "F20ABA999E224D5B291B2A12A82F11F3",
    "Hm_lvt_b154c617c7df029eb25820f51d69b52b": "1774316633",
    "Hm_lpvt_b154c617c7df029eb25820f51d69b52b": "1774316633",
    "HMACCOUNT": "1F21D4ACEEE3DEBE"
}
url = "https://e.sinochemitc.com/cms/channel/ywgg1qb/index.htm"
params = {
    "pageNo": "2"
}
response = requests.get(url, headers=headers, params=params)

print(response.text)
print(response)