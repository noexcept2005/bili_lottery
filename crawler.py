import requests
import datetime
import time
import json
import urllib3

urllib3.disable_warnings()

# ========= 需要你填写 =========
# 带图片的动态type要改为11，oid是另外的oid，用F12查看最大的json包，传参里有个oid，那个oid才是带图片的动态真正的oid
# oid也可以用https://api.vc.bilibili.com/dynamic_svr/v1/dynamic_svr/get_dynamic_detail?dynamic_id=【带图动态的url后几位数字】查询，返回的rid即是爬取动态评论所需要的oid

OID = 1137666373529370633      # 动态ID（type=11 时为图文动态）
RID = 374688799
COOKIES = 												""                   # 作者的 Cookies
TYPE = 11                        # 评论区类型 17 = 文本动态   11 = 相簿（图文）
SORT = 0                       # 0按时间
NOHOT = 0                      # 不显示热评
PAGE_SIZE = 20
PROXY = {
    'http': 'http://127.0.0.1:7890',
    'https': 'http://127.0.0.1:7890',
}                   # 如需代理
# ==============================

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    "Referer": f"https://www.bilibili.com/opus/{OID}?spm_id_from=333.1387.0.0",
    "Cookie": COOKIES
}

# ✨ 新增：截止时间设置（仅此时间前的评论才有资格）
DEADLINE_TS = int(datetime.datetime(2025, 11, 23, 0, 0, 0).timestamp())  # 北京时间

def get_comment_page(pn):
    url = "https://api.bilibili.com/x/v2/reply"
    params = {
        "type": TYPE,
        "oid": RID,
        "sort": SORT,
        "nohot": NOHOT,
        "ps": PAGE_SIZE,
        "pn": pn
    }
    try:
        # print(f"url={url}, params={params}, headers={HEADERS}")
        resp = requests.get(url, params=params, headers=HEADERS, timeout=10, verify=False, proxies=PROXY)
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        print(f"获取第 {pn} 页失败：", e)
        return None


def is_vip(reply_json):
    """检查是否大会员"""
    try:
        vip_status = reply_json["member"]["vip"]["vipStatus"]
        return vip_status == 1
    except:
        return False
        
def is_following_me(uid):
    url = "https://api.bilibili.com/x/web-interface/relation"
    params = {"mid": uid}
    try:
        resp = requests.get(url, params=params, headers=HEADERS, timeout=6)
        data = resp.json()
    except Exception:
        return False

    if "data" not in data or "be_relation" not in data["data"] or "attribute" not in data["data"]["be_relation"]:
        return False

    attr = data["data"]["be_relation"]["attribute"]
    # print("attr="+str(attr))
    # 2 = 已关注；6 = 好友（互关）
    return attr in (2, 6)


def extract_non_vip_uids():
    mids = set()
    pn = 1
    total_pages = None

    while True:
        data = get_comment_page(pn)
        if not data or data.get("code") != 0:
            print(f"第 {pn} 页数据异常，停止: {str(data)}")
            break

        page = data["data"]["page"]
        replies = data["data"].get("replies") or []

        # 第一次计算总页数
        if total_pages is None:
            total_count = page["count"]
            total_pages = (total_count + PAGE_SIZE - 1) // PAGE_SIZE
            print(f"总评论数: {total_count}, 总页数: {total_pages}")

        # 处理每条评论
        for r in replies:
            mid = r["member"]["mid"]
            
            ctime = r.get("ctime", 0)

            # 时间过滤
            if ctime >= DEADLINE_TS:
                print("跳过过期评论：" + str(mid))
                continue
                
            # 必须粉丝
            if not is_following_me(mid):
                print("跳过非粉丝：" + str(mid))
                continue
                
            if is_vip(r["member"]):
                print("跳过大会员：" + str(mid))
                continue
                
            mids.add(mid)

        print(f"第 {pn}/{total_pages} 页完成，当前符合条件的非大会员数量：{len(mids)}")

        if pn >= total_pages:
            break

        pn += 1
        time.sleep(0.2)   # 防风控

    return mids


if __name__ == "__main__":
    print("请稍后...")
    result = extract_non_vip_uids()

    # 保存
    with open("uids.txt", "w", encoding="utf-8") as f:
        for mid in result:
            f.write(str(mid) + "\n")

    print(f"\n完成！共写入 {len(result)} 条用户ID 到 uids.txt")
