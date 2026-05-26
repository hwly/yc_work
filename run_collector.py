import re, json, time, requests
from bs4 import BeautifulSoup
from collections import Counter

BASE = "https://www.chdtp.com"
COOKIE_VAL = "e1f1cd3d0fc8321773ed61d773440a622c9ee6ca.4588c40b671b8e5406a34f8954c3781e199b6b4e2643f328fac4dfa07acfdcb9d2dccce8e15b8c3d36478a65f573150f37e43238d8922689ac2bada19745c56e.8782fd8a3ae0826790bed9ea611a08b96268827547ae2adf90266e8b473c559db1b55f041b455f7e4314ab48e31ae625"

s = requests.Session()
s.headers.update({"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/147.0.0.0 Safari/537.36"})
s.cookies.set("T89MlEJgG337C6knS", COOKIE_VAL)
s.cookies.set("dsrouteid", "57f50abacbfb8a9c0629447e4ca10ddd")

r = s.get(BASE + "/pages/wzglS/zbhxrgs/zbhxrgs.jsp")
print("Init status:", r.status_code)
print("Cookies:", dict(s.cookies))
if r.status_code != 200:
    print("FAILED")
    exit(1)

ZB = {"1": "单一来源公示", "2": "中标候选人公示", "3": "采购方式公示",
      "4": "异常公告", "5": "采购结果公示"}

all_items = []
for zbtype, name in sorted(ZB.items()):
    r = s.get(BASE + "/webs/displayNewZbhxrgsZxzxAction.action?zbtype=" + zbtype)
    if r.status_code != 200:
        print(f"{name}: status={r.status_code}")
        continue
    soup = BeautifulSoup(r.text, "html.parser")
    items = []
    for row in soup.select("tr[style*='height: 33px']"):
        cells = row.find_all("td")
        if len(cells) < 3:
            continue
        a = cells[1].find("a")
        if not a:
            continue
        href = a.get("href", "")
        m = re.search(r"todetail\('([^']+)','(\d+)'\)", href)
        items.append({
            "id": m.group(1) if m else "",
            "title": a.get("title", "") or a.get_text(strip=True),
            "status": cells[0].get_text(strip=True),
            "pubdate": cells[2].get_text(strip=True).strip("[]") if len(cells) > 2 else "",
        })
    print(f"{name}: {len(items)}")
    all_items.extend(items)
    time.sleep(0.3)

print(f"\nTotal: {len(all_items)}")
for i, item in enumerate(all_items[:10], 1):
    print(f"{i}. [{item['pubdate']}] {item['title'][:60]}")

with open("chdtp_all.json", "w", encoding="utf-8") as f:
    json.dump(all_items, f, ensure_ascii=False, indent=2)
print("Saved to chdtp_all.json")
