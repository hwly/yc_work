import re

import requests
import json
import math
import random

# 保存原始的random函数
original_random = random.random


class DeterministicRandom:
    def __init__(self):
        self.state = 1830453227
        self.modulus = 4294967296
        self.current_seed = None

    def create_generator(self, seed):
        self.current_seed = seed
        self.state = 1830453227  # 重置状态

        def generator():
            self.state = (1664525 * self.state + seed) % self.modulus
            return self.state / self.modulus

        return generator


# 全局随机数管理器
dr = DeterministicRandom()


def shuffle_array(array):
    """重排数组 - 使用当前的Math.random（可能是被重写过的）"""
    # 使用当前的random函数（可能是被重写过的）
    rand_value = random.random()
    print(f"shuffle rand_value: {rand_value}")

    cols = 1 + int(10 * rand_value)
    rows = math.ceil(len(array) / cols)

    result = []
    for row in range(rows):
        for col in range(cols):
            index = col * rows + row
            if index < len(array) and array[index] is not None:
                result.append(array[index])

    return result


def array_fill(arr):
    """模拟Array.prototype.fill的功能"""
    shuffled = shuffle_array(arr)

    # 清空原数组并添加重排后的元素
    arr.clear()
    arr.extend(shuffled)

    # 重写random.random为新的生成器
    random.random = dr.create_generator(2333100694)
    return arr


def hex_char_mapper(hex_array):
    """十六进制字符映射"""
    hex_chars = ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', 'A', 'B', 'C', 'D', 'E', 'F']

    # Fisher-Yates洗牌算法 - 使用当前的random函数
    for i in range(len(hex_chars) - 1, 0, -1):
        j = math.floor(random.random() * (i + 1))
        hex_chars[i], hex_chars[j] = hex_chars[j], hex_chars[i]

    return [hex_chars[int(char, 16)] for char in hex_array]


def get_token(input_str):
    """生成token的主函数"""
    # 重置随机数生成器为初始状态
    random.random = dr.create_generator(495841377)

    chars = list(input_str[:40])

    # 模拟数组的fill方法（这会改变random.random）
    chars = array_fill(chars)

    # 现在random.random已经被array_fill重写了
    token = ''.join(hex_char_mapper(chars))

    conditions = [False, False, True, True, False]

    for i, condition in enumerate(conditions):
        char = chars[i] if i < len(chars) else None
        random_byte = math.floor(128 * random.random())

        should_increment = (char and random_byte % 2 != 0) or (not char and random_byte % 2 != 0)
        if should_increment:
            random_byte += 1

        hex_str = format(random_byte, '02x')
        token += hex_str

    token = '197d84838-' + token.lower()
    print(f"Final token: {token}")
    return token

def get_proxy():
    for i in range(10):
        try:
            _proxy = requests.get('http://172.18.255.7:8081/crawler/proxy_pin_zan/').text
            proxies = {
                "http": "http://{}".format(_proxy),
                "https": "http://{}".format(_proxy)

            }
            return proxies
        except :
            print()
    return ''


headers = {
    "Accept": "application/json, text/plain, */*",
    "Accept-Language": "zh-CN,zh;q=0.9",
    "Cache-Control": "no-cache",
    "Connection": "keep-alive",
    "Content-Type": "application/json;charset=UTF-8",
    "Origin": "https://wzgzw-cg.zhengcaiyun.cn",
    "Pragma": "no-cache",
    "Referer": "https://wzgzw-cg.zhengcaiyun.cn/luban/category?parentId=65955&childrenCode=OtherProcurement&utm=luban.luban-PC-44927.959-pc-websitegroup-navBar-front.4.cec51d10ffb611ef9f12d511fd0f8029",
    "Sec-Fetch-Dest": "empty",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Site": "same-origin",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36",
    "X-Requested-With": "XMLHttpRequest",
    "sec-ch-ua": "\"Google Chrome\";v=\"141\", \"Not?A_Brand\";v=\"8\", \"Chromium\";v=\"141\"",
    "sec-ch-ua-mobile": "?0",
    "sec-ch-ua-platform": "\"Windows\""
}
cookies = {
    # "acw_tc": "0aef342417603266739022252e56f70afd72fcf4b832ef220b96f4e07548fa",
    # "_zcy_log_client_uuid": "00c60720-a7e6-11f0-89c0-2bfbf32b1768",
    # "_c_WBKFRo": "Hs8Vc2wKK6OmOouXx0LzLAgmMF3o2hQHbTKl1Mvj",
    # "_nb_ioWEgULi": "",
    # "acw_sc__v3": "68ec742b223f234afc9fe3bea74c61cbc4d01828",
    # "SERVERID": "c0ff6b8d33817b41e83fdc318f702481|1760326699|1760326673",
    # "ssxmod_itna": "1-GqfhqRxGxmxjxeqYQY4xYqYImBDyAD7KGHDyxWFK0CHDLxn4qGdDuYqrs=4ggAiVBqD8fDO5qNMD05e4wDA5Dnzx7YDt=Sp0x39ZrxhIi7_eh23QW0WxHIYbLnQ4pfaw9tkMX2djtZrQQ4DHxi8DBKiwYnYDemaDCeDQxirDD4DA7PDFxibDievQ4DdaUgvhFgwvDGrDlKDRx07vm3DWaEqnADI3DDz3Dj4i00D4xi3aSohXzbjDi5=z4xea4G1fD0HeGZUDDH9kLDEzKZnKLnw693DvxDknREh23qII43wKqAi320_1rlYYDTAxebisAhqFe=Sw5Ki4WD4b4=_Y0C0k4utKx=R7HDDWMi7M0YthYt7eEw1XLb2kzw7DM7tii=4mxVhKzBxG2xq0qY75th5/DYq2qKYoe04oeveYiVqx4D",
    # "ssxmod_itna2": "1-GqfhqRxGxmxjxeqYQY4xYqYImBDyAD7KGHDyxWFK0CHDLxn4qGdDuYqrs=4ggAiVBqD8fDO5qNwDDcY5t7Q8G4eDFrAi8W1ie4D/z=G8QfnAc68FYqQq2xaPmP96ZkRIPFvG_XifH/k7XmP=RZbs0rw4MpPCfriHQnvhmgPzw=Dqlg9dei9wKzA1sghsPKK_IZ4zYFYqWg3tOS3CS=5EZr7Hm_8HO=FUm/_kVoELV=daBDr6h4xN1rnL_FPURcOc1xHwQlEiUtKrsPE7BI3EUom_DICgsgFvgffneH5efHiRhpdtBENkwyt4GImED4BPtrw=2NRGGp65q=QwZEpZ3nmoq1=Z=D/n5v2tXDvHi68xKRoeVEd2eon73ecohlhXDuHcGBD=fQDbZ54OPwgGzap2oeNCIt2oNcdo2qRj2xG5KDdvU2HBhGco4m3KeALzr87n0etfbtkKbHPEUEbBo5dhqk4hXaKromfA3w2Ih3KeGvZaaR=PrxxXoIcY34eQKjHunoBDcWrvN7pNEctKyLDmjpQC/TyBQ1/imiPNQA4r2e8u2lFmU=yDcQcYXbp8x5lzOKw6KxXQPQn6QYgLLiEzPRT33edKTTjDOlmkR_Ln92GifKDLWF=v2RDdGgjHptinBKwZUvEsW8BpptouyLSGD_RSGvKCRIiaIrWIjXw/BWnxCcGGgD5LxVc5ucBEstiFGPhrPQzxY1GPNpT=5S5F7PI9Rjr9qthaZevOzN2ebP=exIYFh4mhxYqmGKmFDahBkE_F2DnrrbqRtYYthHS2NlYzmuGwtPEWDwiqDe0W9mtT2BP1fr9BxYiN4TScYiDeEaUQMiNlqNG5QWKibADHO7_DeEDD"
}
url = "https://wzgzw-cg.zhengcaiyun.cn/portal/category"
data = {
    "pageNo": 2,
    "pageSize": 15,
    "categoryCode": "ProjectBiddingAnnouncement",
    "_t": 1760326747000
}
session = requests.Session()
data = json.dumps(data, separators=(',', ':'))
proxy = get_proxy()
response = session.post(url, headers=headers, data=data, proxies=proxy, verify=False)

print(response.text)
print(response)
arg1 = re.findall("arg1='(.*?)'", response.text)[0]
acw_v3 = get_token(arg1)
session.cookies.update({'acw_sc__v2': acw_v3})
response = session.post(url, headers=headers, data=data, proxies=proxy, verify=False)
print(response.text)