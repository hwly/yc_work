import requests


headers = {
    "Accept": "application/json, text/javascript, */*; q=0.01",
    "Accept-Language": "zh-CN,zh;q=0.9",
    "Authorization": "Bearer 85b0b718ab6e2805a7eba72558aed5ef",
    "Cache-Control": "no-cache",
    "Connection": "keep-alive",
    "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
    "Origin": "https://ggzyjy.weihai.cn",
    "Pragma": "no-cache",
    "Referer": "https://ggzyjy.weihai.cn/jyxx/003001/transInfo.html",
    "Sec-Fetch-Dest": "empty",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Site": "same-origin",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/147.0.0.0 Safari/537.36",
    "X-Requested-With": "XMLHttpRequest",
    "sec-ch-ua": "\"Google Chrome\";v=\"147\", \"Not.A/Brand\";v=\"8\", \"Chromium\";v=\"147\"",
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": "\"Windows\""
}
cookies = {
    "noOauthRefreshToken": "05a2aa48bacfe6ed073431ef560128c1",
    "JSESSIONID": "BD109A66A46B801CE26C92B0E4C2EA85",
    "oauthClientId": "demoClient",
    "oauthPath": "http://127.0.0.1:8083/EpointWebBuilder",
    "oauthLoginUrl": "http://127.0.0.1:8083/EpointWebBuilder/rest/oauth2/authorize?client_id=demoClient&state=a&response_type=code&scope=user&redirect_uri=",
    "oauthLogoutUrl": "http://127.0.0.1:8083/EpointWebBuilder/rest/oauth2/logout?redirect_uri=",
    "noOauthAccessToken": "85b0b718ab6e2805a7eba72558aed5ef",
    "lastAccessTimestamp": "1777283091096"
}
url = "https://ggzyjy.weihai.cn/EpointWebBuilder/rest/frontAppCustomAction/getPageInfoListNew"
data = {
    "params": "{\"siteGuid\":\"7eb5f7f1-9041-43ad-8e13-8fcb82ea831a\",\"categoryNum\":\"003001\",\"kw\":\"\",\"startDate\":\"\",\"endDate\":\"\",\"pageIndex\":1,\"pageSize\":12,\"area\":\"\"}"
}
response = requests.post(url, headers=headers, data=data)

print(response.text)
print(response)