from datetime import datetime
import re

def chinese_number_to_int(cn_num):
    """中文数字转整数"""
    cn_digits = {
        '零': 0, '一': 1, '二': 2, '三': 3, '四': 4,
        '五': 5, '六': 6, '七': 7, '八': 8, '九': 9,
        '十': 10, '百': 100, '千': 1000, '万': 10000
    }
    
    # 处理10-19
    if cn_num == '十':
        return 10
    if cn_num.startswith('十'):
        return 10 + (cn_digits.get(cn_num[1], 0) if len(cn_num) > 1 else 0)
    
    # 处理20-99
    if '十' in cn_num:
        parts = cn_num.split('十')
        tens = 10 if not parts[0] else cn_digits.get(parts[0], 0) * 10
        units = cn_digits.get(parts[-1], 0) if parts[-1] else 0
        return tens + units
    
    # 处理其他数字
    result = 0
    for char in cn_num:
        if char in cn_digits:
            result += cn_digits[char]
    return result

def chinese_datetime_to_datetime(text):
    """通用中文日期时间转换函数"""
    # 预处理：保留标记以便后续匹配，但统一分隔符
    text = re.sub(r'[年月日时分秒]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    
    # 提取数字部分
    def extract_numbers(pattern, conv_func=int):
        match = re.search(pattern, text)
        if not match:
            return None
        num_str = match.group()
        try:
            return conv_func(num_str)
        except:
            return None
    
    # 尝试不同的日期格式
    patterns = [
        (r'二零二[一二三四五六七八九零]+', lambda x: 2000 + chinese_number_to_int(x[3:])),
        (r'二[一二三四五六七八九零]+', lambda x: chinese_number_to_int(x[1:]) + 1900),
        (r'二十[一二三四五六七八九零]+', lambda x: chinese_number_to_int(x[1:]) + 1900),
        (r'二千[一二三四五六七八九零]+', lambda x: 2000 + chinese_number_to_int(x[2:])),
    ]
    
    year = None
    for pattern, conv in patterns:
        year = extract_numbers(pattern, conv)
        if year:
            break
    
    # 提取月、日、时、分、秒
    month = extract_numbers(r'([一二三四五六七八九十][一二三四五六七八九]?)', chinese_number_to_int)
    day = extract_numbers(r'([一二三四五六七八九十][一二三四五六七八九]?)', chinese_number_to_int)
    
    # 尝试从时间部分提取
    time_parts = []
    if '时' in text or '分' in text or '秒' in text:
        # 找到最后一个包含时间信息的位置
        last_space = text.rfind(' ')
        if last_space != -1:
            time_section = text[last_space+1:]
            time_parts = re.findall(r'([一二三四五六七八九十][一二三四五六七八九]?)', time_section)
    
    # 确定月、日、时、分、秒的值
    hour = None
    minute = None
    second = None
    
    # 如果有明确的时间标记，优先匹配
    hour_match = re.search(r'([一二三四五六七八九十][一二三四五六七八九]?)时', text)
    if hour_match:
        hour = chinese_number_to_int(hour_match.group(1))
    elif time_parts:
        hour = chinese_number_to_int(time_parts[0]) if len(time_parts) >= 1 else None
    
    minute_match = re.search(r'([一二三四五六七八九十][一二三四五六七八九]?)分', text)
    if minute_match:
        minute = chinese_number_to_int(minute_match.group(1))
    elif time_parts:
        minute = chinese_number_to_int(time_parts[1]) if len(time_parts) >= 2 else None
    
    second_match = re.search(r'([一二三四五六七八九十][一二三四五六七八九]?)秒', text)
    if second_match:
        second = chinese_number_to_int(second_match.group(1))
    elif time_parts:
        second = chinese_number_to_int(time_parts[2]) if len(time_parts) >= 3 else None
    
    # 构建datetime对象
    if year and month and day:
        time_args = [year, month, day]
        if hour is not None:
            time_args.append(hour)
        if minute is not None:
            time_args.append(minute)
        if second is not None:
            time_args.append(second)
        
        try:
            return datetime(*time_args)
        except ValueError:
            return None
    
    return None

# 测试用例
test_cases = [
    '二零二六年一月二九日九时四十五分',
    '二零二六年1月29日',
    '2026年1月29日',
    '二十六年一月二九日',
    '二零二六年十二月三十一日',
    '二零二六年一月一日零时零分',
    '二零二六年二月十四日下午三点',
    '二零二六年三月八日上午10点30分',
    '二零二五年十二月三十一日23时59分59秒'
]

for test in test_cases:
    result = chinese_datetime_to_datetime(test)
    print(f"输入: {test:<40} 输出: {result}")