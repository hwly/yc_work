# -*- coding: utf-8 -*-
exec(open('split_names.py', encoding='utf-8').read().split('def split_names')[0])

input_str = '钱学森孙家栋'
print(f"Input: {input_str}")
print(f"'钱' in COMMON_SURNAMES: {'钱' in COMMON_SURNAMES}")
print(f"'孙' in COMMON_SURNAMES: {'孙' in COMMON_SURNAMES}")
print(f"'家' in COMMON_SURNAMES: {'家' in COMMON_SURNAMES}")
print(f"'栋' in COMMON_SURNAMES: {'栋' in COMMON_SURNAMES}")

for i, ch in enumerate(input_str):
    print(f"Position {i}: '{ch}' -> {ch in COMMON_SURNAMES}")
