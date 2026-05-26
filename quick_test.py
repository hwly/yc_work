# -*- coding: utf-8 -*-
exec(open('split_names.py', encoding='utf-8').read().split('test_cases')[0])

tests = [
    '钱学森孙家栋',
    '阿明阿华阿强',
    '诸葛孔明司马懿',
]

with open('quick_output.txt', 'w', encoding='utf-8') as f:
    for t in tests:
        f.write(split_names(t) + '\n')
