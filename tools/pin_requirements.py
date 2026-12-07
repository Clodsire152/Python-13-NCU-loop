# tools/pin_requirements.py —— 把「現在電腦上能正常跑的套件版本」寫進 requirements.txt
# 用法（先啟動虛擬環境，並確認 streamlit run app.py 正常）：
#     python tools/pin_requirements.py
# 之後組員 pip install -r requirements.txt 就會裝到一模一樣的版本，不會因為套件改版而壞掉。

import os
from importlib import metadata   # Python 內建：查詢已安裝套件的版本

PACKAGES = ["streamlit", "requests", "python-dotenv"]
MIN_STREAMLIT = (1, 40)          # 地圖元件、簽到視窗、st.html 需要的最低版本


def version_tuple(text):
    """'1.45.1' → (1, 45)"""
    parts = text.split(".")
    return (int(parts[0]), int(parts[1]))


def main():
    """讀取版本並寫入 requirements.txt"""
    lines = ["# 由 tools/pin_requirements.py 自動產生：鎖定測試過、能正常執行的版本",
             "# 要升級套件時：pip install -U 套件名稱 → 測試 → 再執行一次這個檔案"]
    for name in PACKAGES:
        try:
            v = metadata.version(name)
        except metadata.PackageNotFoundError:
            print("❌ 找不到", name, "，請先執行 pip install -r requirements.txt（並確認已啟動虛擬環境）")
            return
        if name == "streamlit" and version_tuple(v) < MIN_STREAMLIT:
            print("❌ streamlit 版本太舊（", v, "），請先執行 pip install -U streamlit")
            return
        lines.append(name + "==" + v)
        print("✅", name, v)
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "requirements.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print("已寫入 requirements.txt，記得 git add requirements.txt 後 commit、push")


if __name__ == "__main__":
    main()
