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
    '龙', '史', '陶', '黎', '贺', '顾', '毛', '郝', '龚', '邵',
    '向', '钱'
}

def split_names(input_str):
    if not input_str:
        return ""
    
    names = []
    i = 0
    n = len(input_str)
    
    while i < n:
        if input_str[i] in COMMON_SURNAMES:
            j = i + 1
            found = False
            while j < n:
                if input_str[j] in COMMON_SURNAMES:
                    if j - i >= 2:
                        remaining_after_j = n - j
                        if remaining_after_j < 2:
                            names.append(input_str[i:])
                            i = n
                            found = True
                            break
                        
                        is_consecutive_next = (j + 1 < n and input_str[j + 1] in COMMON_SURNAMES)
                        
                        if is_consecutive_next:
                            if j - i == 4:
                                names.append(input_str[i:i + 3])
                                i = i + 3
                                found = True
                                break
                            else:
                                names.append(input_str[i:j + 1])
                                i = j + 1
                                found = True
                                break
                        else:
                            names.append(input_str[i:j])
                            i = j
                            found = True
                            break
                j += 1
            
            if not found:
                remaining = input_str[i:]
                if len(remaining) == 1 and names:
                    names[-1] += remaining
                else:
                    names.append(remaining)
                break
        else:
            if names:
                surname_pos = None
                for k in range(i, n):
                    if input_str[k] in COMMON_SURNAMES:
                        surname_pos = k
                        break
                
                if surname_pos is None:
                    remaining = input_str[i:]
                    while len(remaining) > 3:
                        names.append(remaining[:3])
                        remaining = remaining[3:]
                    if remaining:
                        names.append(remaining)
                    break
                
                end = surname_pos + 1
                while end < n and input_str[end] not in COMMON_SURNAMES:
                    end += 1
                
                if end < n and n - end == 1:
                    names.append(input_str[i:])
                    break
                else:
                    names.append(input_str[i:end])
                    i = end
            else:
                first_surname = None
                for k in range(i, n):
                    if input_str[k] in COMMON_SURNAMES:
                        first_surname = k
                        break
                
                if first_surname is None:
                    remaining = input_str[i:]
                    while len(remaining) > 3:
                        names.append(remaining[:3])
                        remaining = remaining[3:]
                    if len(remaining) == 2:
                        names.append(remaining)
                    elif len(remaining) == 1 and names:
                        names[-1] += remaining
                    elif remaining:
                        names.append(remaining)
                    break
                elif first_surname > i:
                    names.append(input_str[i:first_surname])
                    i = first_surname
                else:
                    i += 1
    
    return "；".join(names)

test_cases = [
    '李金玉王声豪王声滕',
    '袁霞陈绍权陈援孙晓霞',
    '唐一元张述英唐俊杰',
    '曾利权曾烨张淑文',
    '王子江江熊石董文轩',
    '苏轼荣向余陆',
    '钱学森孙家栋',
    '阿明阿华阿强',
]

with open("test_output.txt", "w", encoding="utf-8") as f:
    for test in test_cases:
        result = split_names(test)
        f.write(f"{test} -> {result}\n")
print("测试完成")
