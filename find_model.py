# find_model.py —— 找出「現在能用」的模型（在終端機執行：python find_model.py）
#
# 做法：
#   1. 跟 AI 服務要「你的帳號可以用的模型清單」
#   2. 挑出名稱裡有 flash 或 lite 的（速度快、免費額度比較多）
#   3. 每個模型實際問一個小問題，看哪些會回答
#   4. 印出建議的 AI_MODEL=… 那一行，直接貼進 .env
#
# 每個模型之間會暫停幾秒，避免超過免費額度；整個過程大約 1 分鐘。

import time

import ai_helper

try:
    import requests
except ImportError:
    requests = None

MAX_TRY = 8          # 最多測幾個模型
PAUSE_SECONDS = 4    # 每個模型之間暫停幾秒


def list_models(url, headers):
    """向服務要模型清單，回傳模型 id 的 list（失敗回傳 None）"""
    models_url = url.replace("/chat/completions", "/models")
    try:
        response = requests.get(models_url, headers=headers, timeout=15)
    except Exception as error:
        print("❌ 取得模型清單失敗：", str(error)[:150])
        return None
    if response.status_code != 200:
        print("❌ 取得模型清單失敗：", ai_helper.explain_http_error(response.status_code, response.text))
        return None
    try:
        data = response.json()["data"]
    except (ValueError, KeyError, TypeError):
        print("❌ 模型清單格式看不懂：", response.text[:150])
        return None
    ids = []
    for m in data:
        model_id = str(m.get("id", ""))
        if model_id.startswith("models/"):
            model_id = model_id[len("models/"):]     # Gemini 的 id 前面會有 models/
        if model_id != "" and model_id not in ids:
            ids.append(model_id)
    return ids


def pick_candidates(ids):
    """挑出適合的聊天模型：名稱有 flash 或 lite，排除語音、圖片、嵌入等特殊用途的模型"""
    skip_words = ["embedding", "image", "audio", "tts", "live", "vision", "veo", "imagen", "aqa", "robotics"]
    result = []
    for model_id in ids:
        lower = model_id.lower()
        if "flash" not in lower and "lite" not in lower:
            continue
        bad = False
        for w in skip_words:
            if w in lower:
                bad = True
        if not bad:
            result.append(model_id)
    return result[:MAX_TRY]


def main():
    """列出模型並逐一測試"""
    print("=" * 50)
    print("找出現在能用的 AI 模型")
    print("=" * 50)
    if requests is None:
        print("❌ 沒有安裝 requests，請先 pip install -r requirements.txt")
        return
    url, headers, model_text, problem = ai_helper.build_request()
    if problem != "" and "AI_MODEL" not in problem:
        print("❌ .env 設定有誤：", problem)
        return
    ids = list_models(url, headers)
    if ids is None:
        return
    print("你的帳號可以用的模型共", len(ids), "個")
    candidates = pick_candidates(ids)
    if len(candidates) == 0:
        print("沒有找到名稱含 flash／lite 的模型，全部模型如下，請挑一個聊天用的填進 AI_MODEL：")
        for model_id in ids:
            print("  ", model_id)
        return
    print("測試以下模型（每個之間暫停", PAUSE_SECONDS, "秒）：")
    working = []
    for model_id in candidates:
        content, message, try_next = ai_helper.call_one_model(url, headers, model_id, "連線測試，只回答：好", "請回答", 30)
        if content is not None:
            print("  ✅", model_id)
            working.append(model_id)
        else:
            print("  ❌", message[:90])
            if not try_next:
                print("金鑰或權限有問題，停止測試。")
                return
        time.sleep(PAUSE_SECONDS)
    print("-" * 50)
    if len(working) == 0:
        print("目前沒有模型能回答（大多是 503 忙碌）。請過 10～30 分鐘再執行一次。")
        print("也可以到 AI Studio 的 Playground 直接打字測試：如果那裡也失敗，就是 Google 那邊在忙。")
    else:
        print("把下面這一行貼進 .env（取代原本的 AI_MODEL），存檔後執行 python check_ai.py：")
        print()
        print("AI_MODEL=" + ",".join(working[:3]))
    print("=" * 50)


if __name__ == "__main__":
    main()
