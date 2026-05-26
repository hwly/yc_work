import json
import math
import random

# 保存原始的random函数
import re

import requests
from loguru import logger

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


def get_acw_sc__v2(input_str):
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


# 测试一致性的函数
def test_consistency():
    """测试同一输入是否产生相同输出"""
    test_input = '5ffcd9bd484bacf4373ca4bf1a4ea824b008514bb7dfc979c0'

    print("=== 第一次运行 ===")
    result1 = get_acw_sc__v2(test_input)

    print("\n=== 第二次运行 ===")
    result2 = get_acw_sc__v2(test_input)

    print(f"\n=== 测试结果 ===")
    print(f"结果是否一致: {result1 == result2}")
    if result1 == result2:
        print(f"Token: {result1}")
    else:
        print(f"第一次: {result1}")
        print(f"第二次: {result2}")


if __name__ == "__main__":
    headers = {
        "Accept": "*/*",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
        "Content-Type": "application/json",
        "User-Agent": "PostmanRuntime-ApipostRuntime/1.1.0"
    }
    _proxy = requests.get('http://172.18.255.7:8081/crawler/proxy_pin_zan/').text

    url = "http://159.75.238.163:5551/captcha"
    data = {"appkey": "c86bd64a579b675ba6169b88307aa21a", "IP": _proxy, "referrer": "", "href": "", "key": "wlbniubi",
            "proxy_type": ""}
    response = requests.post(url, headers=headers, data=json.dumps(data))

    print(response.text)

    proxies = {
        "http": "http://{}".format(_proxy),
        "https": "http://{}".format(_proxy)

    }

    headers = {
        "Accept": "*/*",
        "Accept-Language": "zh-CN,zh;q=0.9",
        "Cache-Control": "no-cache",
        "Connection": "keep-alive",
        "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
        "Origin": "https://www.tmsf.com",
        "Pragma": "no-cache",
        "Referer": "https://www.tmsf.com/newhouse/property_33_2868524754_price.htm?isopen=&presellid=&buildingid=&area=&allprice=&housestate=&housetype=&page=10",
        "Sec-Fetch-Dest": "empty",
        "Sec-Fetch-Mode": "cors",
        "Sec-Fetch-Site": "same-origin",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36",
        "X-Requested-With": "XMLHttpRequest",
        "sec-ch-ua": "\"Chromium\";v=\"140\", \"Not=A?Brand\";v=\"24\", \"Google Chrome\";v=\"140\"",
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": "\"Windows\""
    }
    cookies = {

    }
    url = "https://www.tmsf.com/newhouse/NewPropertyHz_createPresellInfo.jspx"
    params = {
        "sid": "330184",
        "presellid": "12796316",
        "propertyid": "2858409790",
    }
    # cookies["acw_sc__v2"] = "197d84838-bbf39ba42bb50303212b4dd4260f712952731254607e09155e"

    # response = requests.post(url, headers=headers, cookies=cookies, params=params, data=data,proxies={})
    # print(response.text)



    response = requests.get(url, headers=headers, cookies=cookies, params=params,  proxies=proxies, verify=False)

    arg1 = re.findall("arg1='(.*?)'", response.text)

    if arg1:
        # acw_sc__v2 = get_token(arg1[0])
        acw_sc__v2 = get_acw_sc__v2(arg1[0])
        cookies = {
            'acw_sc__v2': acw_sc__v2
        }
        print(acw_sc__v2)
        print(data)
        response = requests.get(url, headers=headers, cookies=cookies, data=data, proxies=proxies, verify=False)

        logger.info(response.content.decode())
