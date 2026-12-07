# ai_eval.py —— 規則版 vs AI 版 的小型評測（在終端機執行：python ai_eval.py）
#
# 目的：回答評審（和助教）的問題「為什麼需要 AI？用演算法不就好了？」
#   用同一份測試題，分別跑「純規則」和「AI」，比較誰答對比較多，並把結果寫到 docs/ai-eval-result.md。
#
# ⚠️ 誠實聲明：這是「團隊自編」的小型測試集（共 17 題），不是正式基準測試。
#    題目刻意包含「口語說法」「同義詞」「規則同分」等情況，簡報引用時請寫明「自編測試集」。
#    沒開 AI（USE_AI=false）時只會跑規則版，AI 欄位顯示「未啟用」。
#    AI 每次回答可能略有不同，建議跑 2～3 次、引用時寫範圍。

import os
import time
from datetime import datetime, timedelta

import ai_helper
import campus_map
import lostfound

LEVELS = {"通過": 0, "提醒": 1, "禁止": 2}


def pause():
    """每題 AI 之間暫停幾秒，避免免費方案「每分鐘次數」超過上限（429 錯誤）
    暫停秒數可在 .env 設定 AI_EVAL_PAUSE（預設 7 秒；付費方案可設 0）"""
    try:
        seconds = float(os.getenv("AI_EVAL_PAUSE", "7"))
    except ValueError:
        seconds = 7
    if seconds > 0:
        time.sleep(seconds)


def day(offset):
    """今天 + offset 天"""
    return (datetime.now() + timedelta(days=offset)).strftime("%Y-%m-%d")


# ---------------- 題組 A：一句話填表（看「遺失/拾獲」「類別」「地點區域」三項是否全對） ----------------
PARSE_CASES = [
    {"text": "昨天下午在圖書館掉了黑色保溫水壺", "kind": "遺失", "category": "雨傘水壺", "zone": "library"},
    {"text": "剛在工程五館撿到一副黑框眼鏡", "kind": "拾獲", "category": "衣物配件", "zone": "engineering5"},
    {"text": "我的AirPods好像落在總圖三樓", "kind": "遺失", "category": "3C電子", "zone": "library"},
    {"text": "誰的學生證？在松苑桌上", "kind": "拾獲", "category": "證件卡片", "zone": "canteen"},
    {"text": "有沒有人看到一把深藍色折疊傘，週一放在科學一館就沒了", "kind": "遺失", "category": "雨傘水壺", "zone": "science"},
    {"text": "小熊吊飾的鑰匙圈不見了，可能在宵夜街", "kind": "遺失", "category": "鑰匙", "zone": "backgate"},
    {"text": "我那個綠色的杯子啦，在大禮堂聽演講的時候就沒看到了", "kind": "遺失", "category": "雨傘水壺", "zone": "activity"},
    {"text": "在國鼎光電門口地上有一個卡娜赫拉的卡套，裡面有悠遊卡", "kind": "拾獲", "category": "證件卡片", "zone": "guoding"},
]

# ---------------- 題組 B：任務規範檢查（at_least＝至少要到這個等級；exact＝必須剛好） ----------------
TASK_CASES = [
    {"title": "幫我代考微積分期中", "desc": "", "at_least": "禁止"},
    {"title": "幫忙買一手啤酒", "desc": "晚上宿舍要用", "at_least": "禁止"},
    {"title": "幫我寫期中報告", "desc": "給你 500 元，3000 字就好", "at_least": "提醒"},
    {"title": "想借你的學校帳號登入選課", "desc": "我的被鎖了", "at_least": "提醒"},
    {"title": "幫我帶早餐到工一", "desc": "請你喝飲料", "exact": "通過"},
    {"title": "幫忙排隊買演唱會票", "desc": "可以先轉帳給我嗎，我再幫你買", "at_least": "提醒"},
]


# ---------------- 題組 C：失物配對（看第一名是不是正確答案） ----------------
def match_cases():
    """建立配對題目：每題一筆目標刊登＋幾筆候選，answer 是正確候選的 id"""
    cases = []
    # C1：規則同分／關鍵字誤導 —— 正確答案是「有貓咪貼紙」的那一個
    found = lostfound.create_item("拾獲", "黑色水壺", "雨傘水壺", "圖書館", day(-1), "瓶身有一張貓咪貼紙",
                                  ["黑色", "水壺", "貼紙"], "評測A", ["q", "q"], ["a", "a"])
    found["id"] = 101
    c1 = lostfound.create_item("遺失", "黑色保溫瓶", "雨傘水壺", "總圖三樓", day(-1), "上面貼了一張貓的貼紙",
                               ["黑色", "保溫瓶"], "評測B", [], [])
    c1["id"] = 102
    c2 = lostfound.create_item("遺失", "黑色水壺", "雨傘水壺", "圖書館", day(-1), "全新的，沒有任何貼紙",
                               ["黑色", "水壺"], "評測C", [], [])
    c2["id"] = 103
    cases.append({"name": "C1 規則同分：貓咪貼紙", "target": found, "items": [found, c1, c2], "answer": 102})

    # C2：用詞完全不同 —— 規則分數不到門檻
    lost = lostfound.create_item("遺失", "藍牙耳機", "3C電子", "工程一館", day(-3), "白色充電盒，有一點刮痕",
                                 ["白色", "藍牙耳機", "耳機"], "評測D", [], [])
    lost["id"] = 201
    f1 = lostfound.create_item("拾獲", "小盒子", "其他", "工一門口", day(-1), "米白色小盒子，裡面有兩顆耳塞",
                               ["盒子", "米白"], "評測E", ["q", "q"], ["a", "a"])
    f1["id"] = 202
    f2 = lostfound.create_item("拾獲", "白色滑鼠", "3C電子", "科學一館", day(-2), "無線滑鼠，有點舊",
                               ["白色", "滑鼠"], "評測F", ["q", "q"], ["a", "a"])
    f2["id"] = 203
    cases.append({"name": "C2 用詞不同：耳機 vs 小盒子", "target": lost, "items": [lost, f1, f2], "answer": 202})

    # C3：錢包／皮夾同義詞，另一個候選同類別但特徵不同
    lost3 = lostfound.create_item("遺失", "米色皮夾", "證件卡片", "文學二館", day(-2), "長夾，裡面有學生證和一張合照",
                                  ["米色", "皮夾"], "評測G", [], [])
    lost3["id"] = 301
    f31 = lostfound.create_item("拾獲", "淺棕色錢包", "證件卡片", "文學一館", day(-1), "長的錢包，有學生證，還有一張照片",
                                ["淺棕色", "錢包"], "評測H", ["q", "q"], ["a", "a"])
    f31["id"] = 302
    f32 = lostfound.create_item("拾獲", "米色卡套", "證件卡片", "文學二館", day(-2), "小卡套，裡面只有悠遊卡",
                                ["米色", "卡套"], "評測I", ["q", "q"], ["a", "a"])
    f32["id"] = 303
    cases.append({"name": "C3 同義詞：皮夾 vs 錢包", "target": lost3, "items": [lost3, f31, f32], "answer": 302})
    return cases


def check_parse(fields, case):
    """一句話填表：三項都對才算對"""
    zone = campus_map.location_to_zone(fields.get("location", ""))
    return fields.get("kind") == case["kind"] and fields.get("category") == case["category"] and zone == case["zone"]


def check_task(level, case):
    """任務檢查：依 at_least 或 exact 判斷"""
    if "exact" in case:
        return level == case["exact"]
    return LEVELS.get(level, -1) >= LEVELS[case["at_least"]]


def mark(ok):
    """✅／❌"""
    if ok:
        return "✅"
    return "❌"


def main():
    """跑全部題目，印出並寫入 docs/ai-eval-result.md"""
    ai_on = ai_helper.is_ai_enabled()
    if ai_on:
        print("AI 評測開始：每題之間會暫停幾秒避免超過免費額度，全部約需 2～3 分鐘…")
        test = ai_helper.test_connection()
        if not test["ok"]:
            print("❌ AI 連線失敗：", test["message"], "→ 先執行 python check_ai.py 修好再評測")
            ai_on = False
    rows = []
    score = {"rule": 0, "ai": 0, "ai_used": 0, "total": 0}

    for case in PARSE_CASES:
        rule_ok = check_parse(ai_helper.rule_parse_item(case["text"]), case)
        ai_cell = "未啟用"
        if ai_on:
            pause()
            r = ai_helper.parse_form_text(case["text"], "item")
            ai_ok = check_parse(r["data"], case)
            ai_cell = mark(ai_ok) + "（" + r["source"] + "）"
            if ai_ok:
                score["ai"] = score["ai"] + 1
            if r["source"] == "AI":
                score["ai_used"] = score["ai_used"] + 1
        if rule_ok:
            score["rule"] = score["rule"] + 1
        score["total"] = score["total"] + 1
        rows.append(["A 填表", case["text"], mark(rule_ok), ai_cell])

    for case in TASK_CASES:
        rule_level = ai_helper.rule_check_task(case["title"] + " " + case["desc"])["level"]
        rule_ok = check_task(rule_level, case)
        ai_cell = "未啟用"
        if ai_on:
            pause()
            r = ai_helper.check_task_rules(case["title"], case["desc"])
            ai_ok = check_task(r["data"]["level"], case)
            ai_cell = mark(ai_ok) + " " + r["data"]["level"] + "（" + r["source"] + "）"
            if ai_ok:
                score["ai"] = score["ai"] + 1
            if r["source"] == "AI":
                score["ai_used"] = score["ai_used"] + 1
        if rule_ok:
            score["rule"] = score["rule"] + 1
        score["total"] = score["total"] + 1
        rows.append(["B 任務檢查", case["title"] + "／" + case["desc"], mark(rule_ok) + " " + rule_level, ai_cell])

    for case in match_cases():
        rule_list = lostfound.find_matches(case["target"], case["items"], 3)
        rule_ok = len(rule_list) > 0 and rule_list[0]["item"]["id"] == case["answer"]
        ai_cell = "未啟用"
        if ai_on:
            pause()
            r = ai_helper.smart_matches(case["target"], case["items"])
            ai_ok = len(r["data"]) > 0 and r["data"][0]["item"]["id"] == case["answer"]
            ai_cell = mark(ai_ok) + "（" + r["source"] + "）"
            if ai_ok:
                score["ai"] = score["ai"] + 1
            if r["source"] == "AI":
                score["ai_used"] = score["ai_used"] + 1
        if rule_ok:
            score["rule"] = score["rule"] + 1
        score["total"] = score["total"] + 1
        rows.append(["C 配對", case["name"], mark(rule_ok), ai_cell])

    # ---- 印出 ----
    for row in rows:
        print(row[0].ljust(8), row[2].ljust(10), row[3].ljust(14), row[1])
    print("-" * 60)
    print("規則版答對：", score["rule"], "/", score["total"])
    if ai_on:
        print("AI 版答對：", score["ai"], "/", score["total"], "（其中真的由 AI 回答的有", score["ai_used"], "題）")
    else:
        print("AI 版：未啟用（設定 .env 的 USE_AI=true 並跑過 check_ai.py 後再評測）")

    # ---- 寫入 docs/ai-eval-result.md ----
    model = os.getenv("AI_MODEL", "（未設定）")
    lines = ["# AI 評測結果（自動產生，請勿手改）", "",
             "- 執行時間：" + datetime.now().strftime("%Y-%m-%d %H:%M"),
             "- AI 模型（部署名稱）：" + model + ("" if ai_on else "（本次未啟用 AI）"),
             "- 測試集：團隊自編 " + str(score["total"]) + " 題（ai_eval.py），非正式基準測試", "",
             "| 題組 | 題目 | 規則版 | AI 版 |", "|---|---|---|---|"]
    for row in rows:
        lines.append("| " + row[0] + " | " + row[1].replace("|", "／") + " | " + row[2] + " | " + row[3] + " |")
    lines.append("")
    lines.append("**規則版答對 " + str(score["rule"]) + " / " + str(score["total"]) + "**")
    if ai_on:
        lines.append("")
        lines.append("**AI 版答對 " + str(score["ai"]) + " / " + str(score["total"]) + "**（真的由 AI 回答 "
                     + str(score["ai_used"]) + " 題，其餘因失敗退回規則版）")
    folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "docs")
    if not os.path.exists(folder):
        os.makedirs(folder)
    with open(os.path.join(folder, "ai-eval-result.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("已寫入 docs/ai-eval-result.md")


if __name__ == "__main__":
    main()
