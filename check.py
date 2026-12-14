import re, json, sys

src = open('index.html', encoding='utf-8').read()

def grab(name):
    m = re.search(r'var\s+' + name + r'\s*=\s*(\[.*?\]);', src, re.S)
    if not m:
        print('NOT FOUND:', name)
        sys.exit(1)
    return json.loads(m.group(1))

VF30 = grab('VF30')
T240 = grab('T240')
MUTUAL = grab('MUTUAL')

vf = set(r[0] for r in VF30)
t = set(r[0] for r in T240)
mu = set(MUTUAL)

print('VF30 条目:', len(VF30), '去重后:', len(vf))
print('T240 条目:', len(T240), '去重后:', len(t))
print('MUTUAL 条目:', len(mu))
print()

def judge(name):
    if name in vf and name in t:
        return '免签30天 + 可过境240小时'
    if name in vf:
        return '免签30天'
    if name in mu:
        return '互免协定' + ('（也可240小时过境）' if name in t else '')
    if name in t:
        return '仅240小时过境'
    return '需要签证'

tests = ['Japan', 'United States', 'Singapore', 'Thailand', 'United Arab Emirates',
         'Qatar', 'Uzbekistan', 'United Kingdom', 'Nigeria', 'India', 'Russia', 'Mexico']
for c in tests:
    print(c.ljust(16), '->', judge(c))

print()
# 一致性检查
overlap = vf & t
print('两个名单重叠国家数:', len(overlap))
print('仅240小时过境(不免签30天)的国家:')
only_t = sorted(t - vf)
print('  ', ', '.join(only_t))
