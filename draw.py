import random
import requests
import re

# ========== 可控随机种子（可复现） ==========
# 种子以作者公示出来的为准，别忘了修改
RANDOM_SEED = 350234
random.seed(RANDOM_SEED)

UID_FILE = "uids.txt"
WINNERS_COUNT = 4

HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Referer": "https://space.bilibili.com/"
}

# ========== 从个人主页获取昵称 ==========
def get_user_nickname(uid):
    """
    访问 https://space.bilibili.com/<uid>
    并从 <title>xxx的个人空间</title> 中提取名字
    """
    url = f"https://space.bilibili.com/{uid}"

    try:
        resp = requests.get(url, headers=HEADERS, timeout=8)
        html = resp.text
    except Exception:
        return "(获取失败)"

    # 正则：匹配 <title>xxx 的个人空间</title>
    m = re.search(r"<title>(.*?)的个人空间", html)
    if m:
        return m.group(1).strip()

    return "(未知用户)"


# ========== 主流程 ==========
with open(UID_FILE, "r", encoding="utf-8") as f:
    uids = [line.strip() for line in f.readlines() if line.strip()]

if len(uids) < WINNERS_COUNT:
    print("人数不足，无法抽奖")
else:
    winners = random.sample(uids, WINNERS_COUNT)

    print("\n===== 抽奖结果 =====")
    winner_list = []

    for idx, uid in enumerate(winners, 1):
        nickname = get_user_nickname(uid)
        winner_list.append((uid, nickname))
        print(f"第 {idx} 位：{uid} {nickname}")
    print("=====================")
    print("       恭喜你们！       ")
    # 保存
    with open("winners.txt", "w", encoding="utf-8") as f:
        for uid, nickname in winner_list:
            f.write(f"{uid}\t{nickname}\n")

    print("\n已保存到 winners.txt")
