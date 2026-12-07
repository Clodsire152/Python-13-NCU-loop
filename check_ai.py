# check_ai.py —— AI 連線檢查（在終端機執行：python check_ai.py）
# 會顯示目前的 .env 設定（金鑰只顯示前後幾碼）、實際問 AI 一個問題，
# 失敗時用中文說明原因與修法。Demo 前一定要跑一次，看到「✅ AI 連線成功」才算準備好。

import ai_helper


def main():
    """印出設定與連線結果"""
    print("=" * 50)
    print("中大圈 NCU Loop —— AI 連線檢查")
    print("=" * 50)
    result = ai_helper.test_connection()
    for key in result["config"]:
        print(key.ljust(12), "=", result["config"][key])
    print("-" * 50)
    if result["ok"]:
        print("✅ AI 連線成功！", result["message"])
        print("   AI 回覆：", result["reply"])
        print("-" * 50)
        sample = ai_helper.parse_form_text("我的AirPods好像落在總圖三樓", "item")
        print("試做一句話填表：「我的AirPods好像落在總圖三樓」")
        print("   來源：", sample["source"])
        print("   結果：", sample["data"]["kind"], "／", sample["data"]["name"], "／", sample["data"]["category"],
              "／", sample["data"]["location"])
        if sample["source"] != "AI":
            print("   ⚠️ 連線成功但填表退回規則版，原因：", ai_helper.LAST_STATUS["message"])
    else:
        print("❌ AI 沒有接通：", result["message"])
        print()
        print("常見修法：")
        print("  ・.env 裡 USE_AI=true（全部小寫），改完要存檔再重跑這個檢查（Streamlit 也要重新啟動）")
        print("  ・401／400 API key：金鑰貼錯或前後有空白")
        print("  ・404：模型名稱打錯（Gemini 看 AI Studio 右上角灰色小字；Azure 填部署名稱）")
        print("  ・429：額度用完，等一分鐘或換模型")
        print("  ・503：對方伺服器忙碌，不是你的錯 → 稍後再試，或 AI_MODEL 用逗號多寫一個備用模型")
        print("    例：AI_MODEL=gemini-3.8-flash,gemini-4-hydrogen")
        if ai_helper.ai_config_summary()["AI_PROVIDER"] == "azure":
            print("  ・Azure：AI_ENDPOINT 只填到 .com，AI_MODEL 填「部署名稱」")
    print("=" * 50)


if __name__ == "__main__":
    main()
