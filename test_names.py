# -*- coding: utf-8 -*-

COMMON_SURNAMES = {
    '王', '李', '张', '刘', '陈', '杨', '黄', '赵', '吴', '周',
    '徐', '孙', '马', '朱', '胡', '郭', '何', '高', '林', '罗',
    '郑', '梁', '谢', '宋', '唐', '许', '韩', '冯', '邓', '曹',
    '彭', '曾', '肖', '田', '董', '袁', '潘', '于', '蒋', '蔡',
    '余', '杜', '叶', '程', '苏', '魏', '吕', '丁', '任', '沈',
    '姚', '卢', '姜', '崔', '钟', '谭', '陆', '汪', '范', '金',
    '石', '廖', '贾', '夏', '韦', '付', '方', '白', '邹', '孟',
    '熊', '秦', '邱', '江', '尹', '薛', '闫', '段', '雷', '侯',
    '龙', '史', '陶', '黎', '贺', '顾', '毛', '郝', '龚', '邵'
}

def split_names(input_str):
    if not input_str:
        return ""
    
    surnames = set(COMMON_SURNAMES)
    n = len(input_str)
    names = []
    i = 0
    
    while i < n:
        if input_str[i] in surnames:
            next_pos = None
            for j in range(i + 1, min(i + 5, n)):
                if input_str[j] in surnames:
                    next_pos = j
                    break
            
            if next_pos is None:
                names.append(input_str[i:])
                break
            
            name_len = next_pos - i
            
            if name_len >= 4:
                if n - next_pos <= 1:
                    names.append(input_str[i:i+3])
                    i = i + 3
                    continue
            
            names.append(input_str[i:next_pos])
            i = next_pos
        else:
            if names:
                surname_idx = None
                for j in range(i, n):
                    if input_str[j] in surnames:
                        surname_idx = j
                        break
                
                if surname_idx is None:
                    names.append(input_str[i:])
                    break
                
                end = surname_idx + 1
                while end < n and input_str[end] not in surnames:
                    end += 1
                
                if end < n and n - end < 2:
                    names.append(input_str[i:])
                    break
                
                names.append(input_str[i:end])
                i = end
            else:
                i += 1
    
    return "；".join(names)

test_cases = [
    '李金玉王声豪王声滕',
    '袁霞陈绍权陈援孙晓霞',
    '唐一元张述英唐俊杰',
    '曾利权曾烨张淑文',
    '王子江江熊石董文轩',
    '苏轼荣向余陆'
]

with open("test_output.txt", "w", encoding="utf-8") as f:
    for test in test_cases:
        result = split_names(test)
        f.write(f"{test} -> {result}\n")
