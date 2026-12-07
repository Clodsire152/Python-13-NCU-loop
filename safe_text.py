# safe_text.py —— 文字安全：防止使用者輸入的內容被當成 HTML、Markdown 連結或程式碼
#
# 為什麼需要？（回應助教提醒的「資安」）
#   網頁會把同學輸入的物品名稱、暱稱、訊息顯示給別人看。
#   如果有人把暱稱取成一段 HTML，或在描述裡放 [點我領獎](http://釣魚網站)，
#   沒處理的話就會在別人的畫面上變成「可以點的連結」，被拿來詐騙。
#
# 兩道防線：
#   1. 存進去之前：clean_input() 把 < > [ ] 和網址的 :// 換成全形，讓它永遠不會變成標籤或連結
#   2. 顯示出來時：放進 HTML 的用 esc()，放進 Markdown（st.markdown / st.write / st.caption）的用 md()

import html
import re

# Markdown 會當成格式符號的字元（前面加反斜線就會照原樣顯示）
MD_SPECIAL = "\\`*_{}[]()#+-.!|<>~:"
NICKNAME_PATTERN = r"^[一-鿿A-Za-z0-9_\-]+$"


def esc(text):
    """放進 HTML 之前跳脫：< 變 &lt;，" 變 &quot;…（用 Python 內建的 html 模組）"""
    if text is None:
        return ""
    return html.escape(str(text), quote=True)


def md(text):
    """放進 Markdown 之前跳脫：每個格式符號前面加反斜線，畫面上看起來一樣，但不會變成連結或粗體"""
    if text is None:
        return ""
    result = ""
    for ch in str(text):
        if ch in MD_SPECIAL:
            result = result + "\\" + ch
        else:
            result = result + ch
    return result


def clean_input(text, max_len=500):
    """使用者輸入的文字在存檔前先清理：
    拿掉控制字元、把 < > [ ] 換成全形、讓網址無法被點擊（:// 換成 ：//），並限制長度"""
    if text is None:
        return ""
    text = str(text)
    cleaned = ""
    for ch in text:
        if ch == "\n" or ch == "\t" or ord(ch) >= 32:
            cleaned = cleaned + ch
    cleaned = cleaned.replace("<", "＜").replace(">", "＞").replace("[", "［").replace("]", "］")
    cleaned = cleaned.replace("://", "：//")
    cleaned = re.sub(r"(?i)www\.", "www．", cleaned)
    cleaned = cleaned.strip()
    if len(cleaned) > max_len:
        cleaned = cleaned[:max_len]
    return cleaned


def clean_list(words, max_len=20):
    """清理一串關鍵字或標籤"""
    result = []
    for w in words:
        c = clean_input(w, max_len)
        if c != "":
            result.append(c)
    return result


def clean_json(value):
    """把 AI 回傳的 JSON 裡「所有文字」都清理一次（AI 也可能被使用者的內容誘導輸出連結）"""
    if isinstance(value, str):
        return clean_input(value, 300)
    if isinstance(value, list):
        result = []
        for v in value:
            result.append(clean_json(v))
        return result
    if isinstance(value, dict):
        result = {}
        for k in value:
            result[k] = clean_json(value[k])
        return result
    return value


def valid_nickname(name):
    """暱稱只能用中文、英文字母、數字、底線、減號（不能有空白、符號、HTML）"""
    return re.match(NICKNAME_PATTERN, name) is not None
