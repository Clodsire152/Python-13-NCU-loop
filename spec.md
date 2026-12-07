<div align="center">

# 🎓 中大圈 NCU Loop｜開發規格（v2）

**找得回物品，幫得上同學，逛得到活動**
一張松鼠校園地圖、三個生活入口、一條安全的站內私訊通道

Microsoft × NCU AI Innovation Demo Day｜AI 創新應用主題挑戰賽
主題：AI for Better Campus & Life｜用 AI，讓學習、校園與生活更好

`Python 3` · `Streamlit` · `JSON` · `Azure OpenAI` · `準即時私訊` · `規則＋AI 雙軌`

</div>

> **v2 修訂說明（2026-12-07）**：章節全部重新編號並修正交叉引用；函式清單更新為程式實際內容；
> 新增第 2 章「問題與觀察」、第 6 章「安全與隱私」、第 7 章「遊戲化」；AI 來源由已停止服務的 GitHub Models 改為 Azure OpenAI。
> 舊版與程式的差異紀錄見 `docs/spec-changes.md`。

## 目錄

1. 專案目標 · 2. 問題與觀察 · 3. 使用者與情境 · 4. 功能範圍 · 5. AI 能力層 · 6. 安全與隱私 · 7. 遊戲化（松鼠地圖、松果、商店）
8. 使用流程與架構 · 9. 技術與限制 · 10. 資料格式 · 11. 檔案結構 · 12. 函式清單 · 13. 測試與驗收 · 14. 風險與備案 · 15. Demo 與評審問答
附錄 A：收到的回饋與回應

---

## 1. 專案目標

**一句話**：讓中大同學在同一個網頁入口**找回遺失物品、互相幫忙、發現校園活動**，並以**站內私訊**安全地聯絡與約定交接。

**主線**：失物招領＋安全私訊。松鼠地圖是入口，任務互助證明私訊通道可共用，活動資訊為精簡版。

| 入口 | 核心行為 |
|---|---|
| 🔎 失物招領（主線） | 一句話刊登 → 規則＋AI 配對 → 驗證問題 → 私訊 → 面交 → 確認拿回 |
| 🤝 任務互助 | 發布代拿、跑腿、揪人 → 規範檢查 → 接單 → 私訊 → 完成 |
| 🎪 活動資訊 | 瀏覽、標記有興趣、輸入興趣讓 AI 推薦 |
| 🗺️ 松鼠地圖 | 每位使用者是一隻中大松鼠，在校園示意地圖上查看各棟建築的失物、任務、活動 |

**設計目標**（是要做到的設計，不是已證明的成效）
1. 第一次使用的同學不看說明也能完成刊登與搜尋。
2. 聯絡一律走站內私訊，**不公開任何個人聯絡方式**。
3. **規則負責快和安全，AI 負責讀懂人話**；每項 AI 功能都有不靠 AI 也能運作的規則版保底。

---

## 2. 問題與觀察

### 2.1 問題陳述（初稿）

中央大學的學生在**遺失物品**、**臨時需要同學幫忙**、**想找校園活動**時，資訊散在多個社群群組與公布欄之間，難以搜尋；
在群組公開聯絡方式給陌生人，也有隱私與詐騙風險。

### 2.2 訪談與觀察（⚠️ 待補）

依 `docs/interview-guide.md` 訪談同學（目標 5 位，最少 2～3 位），把**去識別化的原話**整理在這裡。
**未完成前，簡報不得宣稱「同學普遍認為…」。**

| 受訪者 | 遺失／拾獲經驗 | 當時怎麼找 | 最麻煩或最不安的地方（原話） | 對本服務的看法 |
|---|---|---|---|---|
| A | 待補 | | | |

### 2.3 現有做法比較（⚠️ 部分待查證）

| 管道 | 優點 | 缺點 | 本專案的差異 |
|---|---|---|---|
| LINE／臉書社團貼文 | 人多、即時 | 訊息被洗掉、難搜尋、常需公開聯絡方式 | 結構化搜尋＋配對；站內私訊 |
| 校內既有失物招領管道（待查證：單位、時間） | 有人保管、可信 | 要知道去哪、時間受限 | 不取代：證件類提示同時交給校內管道 |
| 其他校園 App（待查證） | | | |

---

## 3. 使用者與情境

| 角色 | 使用者故事 | 對應功能 |
|---|---|---|
| 遺失者（小宇） | 我想**用一句話刊登**，看到可能的拾獲配對，再**私訊**對方約面交 | M1、CH、AI-1、AI-2 |
| 拾獲者（小晴） | 我想**不公開聯絡方式**，並確認來認領的人真的是失主 | M1、CH、AI-3、AI-5 |
| 任務發布者（小安） | 下雨天想發布「代拿」任務並說明酬勞，由有空的同學接單 | M2、CH、AI-6 |
| 任務接單者（小凱） | 我想瀏覽任務並接下順路的，再私訊確認細節 | M2、CH |
| 新生／社團幹部 | 我想**用興趣找到活動**；社團幹部想**一句話發布**活動 | M3、AI-1、AI-7 |
| 所有使用者 | 我想在地圖上逛校園，順手幫忙，累積松果換裝扮 | MAP、G1～G3 |

---

## 4. 功能範圍

| 編號 | 功能 | 狀態 |
|---|---|---|
| PL | 登入：暱稱＋密碼（加鹽雜湊，示範等級） | ✅ 已完成 |
| CH | 站內私訊（約 3 秒更新）、面交約定、認領驗證、檢舉封鎖、防詐提醒 | ✅ 已完成 |
| M1 | 失物招領：刊登、搜尋、配對、驗證、已尋回 | ✅ 已完成（主線） |
| M2 | 任務互助：發布、瀏覽、接單、完成／取消、規範檢查 | ✅ 已完成 |
| M3 | 活動資訊：發布、瀏覽、有興趣、AI 推薦 | ✅ 精簡版 |
| MAP | 松鼠校園地圖：區域徽章、松鼠移動、搜尋高亮 | ✅ 已完成 |
| G1～G3 | 松果任務、商店、衣櫃（見第 7 章） | ✅ 已完成 |
| M4 | 討論區 | ❌ 不做（縮小範圍） |
| — | 照片上傳 | ❌ 不做 |

**Demo 主線**只演 M1＋CH＋MAP（見 `docs/demo-script.md`）；M2、M3、G1～G3 只在評審問到時展示。

---

## 5. AI 能力層

### 5.1 為什麼需要 AI（完整說法見 `docs/why-ai.md`）

| 交給規則（快、可預測、安全） | 交給 AI（讀懂人話） |
|---|---|
| 配對的第一步篩選、隱私偵測、任務「禁止」判定、防灌分、權限 | 口語句子轉表單、判斷兩段描述是不是同一件東西、規則同分時分辨、產生驗證問題 |

評測：`python ai_eval.py`（團隊自編 17 題）。規則版 2026-12-07 實測 **9/17**；AI 版數字待設定 Azure 後實測填入。

### 5.2 作品中的 AI 功能

| 編號 | 功能 | AI 做什麼 | 規則版保底 |
|---|---|---|---|
| AI-1 | 一句話發布 | 口語句子 → 表單欄位，提醒缺漏 | 物品詞、顏色、地點（含地圖別名）、日期詞 |
| AI-2 | 智慧配對 | 規則放寬門檻找出 ≤8 個候選，AI 讀描述判斷高／中／低並寫理由；可找回規則漏掉的 | 配對評分表（門檻 4）＋模板理由 |
| AI-3 | 隱私守門 | （以規則為主） | 偵測學號、手機、Email、身分證；公開內容遮蔽 |
| AI-4 | 面交安全助手 | 從白名單挑地點、提醒、3 則快速回覆 | 固定白名單＋通用提醒 |
| AI-5 | 認領驗證問題 | 產生「只有失主答得出」的問題 | 依類別的模板 |
| AI-6 | 任務規範檢查 | 只能把「通過」加嚴為「提醒」 | 關鍵字規則；「禁止」只由規則判定 |
| AI-7 | 活動推薦 | 只能從現有活動挑最多 3 個 | 興趣與標籤重疊計分 |

### 5.3 AI 設計原則

1. **人在迴圈**：AI 只提供建議，不自動發布、送出、判定認領、核准任務。
2. **雙軌保底**：`USE_AI=false` 為預設；AI 失敗、逾時、格式錯誤 → 自動退回規則版，**側邊欄顯示失敗原因**（不會默默失效）。
3. **標示來源**：雙軌函式回傳 `{"data", "source": "AI" 或 "規則"}`，畫面標示「🤖 AI 建議」或「📏 規則建議」。
4. **最小資料**：送進 AI 前一律 `mask_sensitive`；驗證答案絕不送給 AI；私訊只送最近 6 則。
5. **不編造**：地點只能出自白名單、推薦只能出自現有活動、配對 id 必須是真實候選；不合法整份作廢。
6. **AI 輸出也要清理**：AI 回傳的文字經 `safe_text.clean_json`，避免被刊登內容誘導輸出連結。
7. **安全規則不外包**：任務「禁止」只由規則判定；規則找到的配對 AI 不能讓它消失。
8. **快取**：同樣的問題不重複呼叫（省額度、加速）。

### 5.4 AI 來源

| 設定 | 說明 |
|---|---|
| `AI_PROVIDER=azure`（推薦） | Azure OpenAI v1 API：`{AI_ENDPOINT}/openai/v1/chat/completions`，header `api-key`，`model`＝部署名稱 |
| `AI_PROVIDER=openai_compatible`（備案） | 任何相容 OpenAI chat/completions 的服務，header `Authorization: Bearer` |
| ~~github~~ | GitHub Models 已於 2026-07-30 停止服務，程式會提示改用 azure |

申請：Azure for Students（學校信箱、免信用卡、100 美元額度、12 個月）。設定後執行 `python check_ai.py`。

---

## 6. 安全與隱私

| 威脅 | 對策 | 程式位置 |
|---|---|---|
| 私訊被第三人讀取 | 每個討論串獨立檔案；只有 owner／peer 可讀寫，每次顯示與寫入前檢查 | `chat.is_participant`、`storage` |
| 詐騙（匯款、驗證碼、站外聯絡、可疑好康、連結） | 送出前偵測並提醒，由使用者決定；系統訊息固定提醒 | `ai_helper.detect_scam_risk` |
| 釣魚連結、HTML 注入 | 輸入時把 `< > [ ]` 與 `://` 換成全形；顯示時 HTML 用 `esc()`、Markdown 用 `md()`；暱稱限定字元 | `safe_text.py`、`auth.register_user` |
| 洗版、騷擾 | 每分鐘最多 5 則；檢舉（記原因與討論串 id）、封鎖 | `chat.too_fast`、`create_report`、`block_user` |
| 可疑對象 | 私訊顯示「3 天內新帳號」「被 2 人以上檢舉」警示 | `app.render_chat_actions` |
| 冒領 | 驗證問題＋拾獲者人工判定；證件類提示交給校內管道 | `chat.verify_claim` |
| 分身帳號刷松果 | 新帳號 24 小時內不能發／收感謝松果；同一對帳號每週一次；每人每天最多收 3 次 | `squirrel.help_reward_problem` |
| 個資外洩 | 公開內容遮蔽學號等；送 AI 前遮蔽；不設聯絡方式欄位 | `ai_helper.mask_sensitive` |
| 密碼外洩 | PBKDF2-SHA256 加鹽、至少 6 碼 | `auth.py` |
| 金鑰外洩 | 只放 `.env`，`.gitignore` 排除 | `.gitignore` |

**限制（誠實聲明）**：登入是示範等級（無防暴力破解、無校方身分驗證）；JSON 檔管理者可直接讀取；
無法完全杜絕分身帳號（V2 需串接校方登入）。

---

## 7. 遊戲化（松鼠地圖、松果、商店）

| 編號 | 功能 | 說明 |
|---|---|---|
| MAP | 松鼠地圖 | 依組員手繪的 `ncu_map_labeled_v3.png` 換算的示意地圖（29 個區域）；一區一個徽章避免雜亂；松鼠位置是「網站上逛到哪」，非 GPS；可隱身 |
| G1 | 松果任務 | 每日簽到（連續加成）、今日 3 個金松果點、每日任務（固定 2＋輪替 3）、每週任務、徽章獎勵 |
| G2 | 商店 | 5 部位 40 件衣服＋10 種毛色；試衣間、購買確認視窗、每日特價；松果只能換虛擬造型 |
| G3 | 中大系列 | 9 件原創設計，只用「NCU」「中大」字樣與松樹、中大湖鴨子元素，**不使用官方校徽** |

**防灌分**：刊登本身不給松果；幫助類松果由被幫助者確認並受第 6 章限制；每個任務限領一次（`ref` 去重複）。

---

## 8. 使用流程與架構

```mermaid
flowchart LR
    A["開啟中大圈"] --> L["登入 / 每日簽到"]
    L --> M["松鼠地圖"]
    M --> F["失物招領"]
    F --> F1["一句話刊登（AI 填表）"]
    F1 --> F2["規則篩選＋AI 判斷是否同一件"]
    F2 --> C1["回答驗證問題 → 私訊"]
    C1 --> C2["防詐提醒 / 面交約定"]
    C2 --> C3["拾獲者人工判定驗證"]
    C3 --> C4["失主確認拿回 → 送松果"]
```

```mermaid
flowchart TB
    U["瀏覽器（Streamlit app.py）"] --> MOD["lostfound / tasks / events / chat / auth"]
    U --> MAP["map_component → 松鼠地圖（HTML+JS）"]
    U --> GAME["squirrel / quests / shop / wardrobe"]
    MOD --> SAFE["safe_text（輸入清理）"]
    MOD --> AI["ai_helper"]
    AI --> G["mask_sensitive 隱私守門"]
    G --> LLM["Azure OpenAI（USE_AI=true）"]
    G --> R["規則版（保底）"]
    MOD --> S["storage"]
    GAME --> S
    S --> J[("data/*.json、data/chats/thread_*.json")]
```

---

## 9. 技術與限制

- Python 3 ＋ Streamlit；資料存 JSON（`data/`），不使用資料庫；讀寫一律 `encoding="utf-8"`
- 程式以 `for`、`if`、`list`、`dict`、函式、讀寫檔為主，每個函式開頭一行中文說明
- 標準函式庫：`json`、`os`、`datetime`、`hashlib`、`re`、`base64`、`html`、`importlib.metadata`
- 例外套件：`requests`、`python-dotenv`；地圖元件為 HTML＋JavaScript（`components/squirrel_map/index.html`）
- 套件版本由 `tools/pin_requirements.py` 鎖定
- **私訊為準即時**：`st.fragment(run_every=3)` 每 3 秒重讀，不是 WebSocket
- **並行寫入**：每個討論串一個檔＋寫入前重新讀檔＋暫存檔原子寫入，仍可能在極短時間衝突；Demo 採單人依序操作
- **部署**：Demo 在本機執行；若放雲端（如 Streamlit Community Cloud），重新啟動時資料會重設
- 酬勞與金流：`reward` 只是文字說明，**平台不經手任何金錢**；松果不能換錢

---

## 10. 資料格式

> 所有示範資料皆為**虛構**（`python seed_data.py` 產生）。

| 檔案 | 每筆主要欄位 |
|---|---|
| `users.json` | nickname、salt、password_hash、created_at |
| `lostfound.json` | id、kind（遺失／拾獲）、name、category、location、date、description、keywords、owner、verify_questions、verify_answers（僅刊登者可見、不送 AI）、status（尋找中／已尋回）、created_at |
| `tasks.json` | id、type、title、description、location、deadline、reward、slots、helpers、keywords、owner、status（招募中／已額滿／已完成／已取消）、created_at |
| `events.json` | id、title、org、category、place、start、end、description、tags、link（只接受 http/https，顯示為按鈕）、owner、interested、created_at |
| `chats/thread_N.json` | id、target_type（item／task）、target_id、target_title、owner、peer、claim_answers、verified（未驗證／通過／未通過／不適用）、meetup、received、messages[{id, sender, text, kind, created_at}] |
| `reports.json` | id、thread_id、reporter、reported、reason、note、status、created_at |
| `blocks.json` | blocker、blocked、created_at |
| `profiles.json` | nickname、fur、owned、owned_furs、outfit{head,face,body,hand,back}、visible、on_board、zone、last_seen、visited_*、checkin、daily、weekly、badge_claimed |
| `pinecones.json` | nickname、amount（購買為負數）、reason、ref（去重複）、giver（幫助類由誰確認）、created_at |

配對評分表（`lostfound.py`）：類別相同 +3、地點相同或同一區 +2、日期相差 ≤1 天 +2／2–3 天 +1（>7 天排除）、關鍵字重疊每個 +1（最多 +3），門檻 ≥4。

---

## 11. 檔案結構

```
├── app.py               # 所有頁面與導覽
├── storage.py           # 讀寫 JSON、編號、時間
├── auth.py              # 註冊、登入、加鹽雜湊
├── lostfound.py         # 失物招領＋配對評分表
├── tasks.py / events.py # 任務互助 / 活動資訊
├── chat.py              # 私訊、面交、驗證、檢舉封鎖、防洗版
├── ai_helper.py         # AI／規則雙軌（AI-1～AI-7）、隱私守門、防詐偵測、AI 連線
├── safe_text.py         # 文字安全（輸入清理、HTML／Markdown 跳脫）
├── campus_map.py        # 地圖區域、地點對應、徽章彙整
├── map_component.py     # 地圖元件的 Python 包裝
├── components/squirrel_map/index.html   # 互動地圖（SVG＋JS）
├── squirrel.py          # 松鼠畫法、位置、松果帳本、防灌分、徽章、排行
├── wardrobe.py / shop.py / quests.py    # 衣服資料 / 商店 / 任務系統
├── seed_data.py         # 產生示範資料
├── check_ai.py          # AI 連線檢查
├── ai_eval.py           # 規則 vs AI 評測
├── tools/pin_requirements.py            # 鎖定套件版本
├── tests/test_core.py   # 自動測試
├── docs/                # why-ai、demo-script、interview-guide、ai-eval-result、ai-log、spec-changes
├── ncu_map_labeled_v3.png               # 組員手繪的校園參考地圖
└── .streamlit/config.toml、.env.example、requirements.txt、README.md、spec.md
```

---

## 12. 函式清單

> 函式名稱、參數、回傳值要改，先改本章並通知全組。雙軌 AI 函式統一回傳 `{"data", "source"}`。

### 12.1 基礎、帳號、文字安全

| 檔案 | 函式 | 用途 |
|---|---|---|
| storage | `load_data(path)`、`save_data(path, data)`、`get_next_id(items)`、`now_text()`、`today_text()`、`find_by_id(items, id)` | 讀寫 JSON、編號、時間 |
| storage | `load_thread(id)`、`save_thread(thread)`、`load_all_threads()` | 私訊檔案（每串一檔） |
| auth | `make_salt()`、`hash_password(password, salt)`、`register_user(users, nickname, password)`、`login_user(users, nickname, password)` | 帳號；暱稱 2–12 字且限定字元，密碼 ≥6 |
| safe_text | `clean_input(text, max_len)`、`clean_list(words)`、`clean_json(value)` | 存檔前清理（含 AI 輸出） |
| safe_text | `esc(text)`、`md(text)`、`valid_nickname(name)` | 顯示前跳脫、暱稱檢查 |

### 12.2 失物、任務、活動

| 檔案 | 函式 | 用途 |
|---|---|---|
| lostfound | `create_item(...)`、`search_items(items, kind, category, keyword, status)` | 建立、搜尋 |
| lostfound | `score_pair(a, b)`、`find_matches(item, items, limit=3, threshold=4)`、`same_zone(a, b)` | 配對評分 |
| lostfound | `mark_resolved(item, nickname)`、`mark_returned(item, thread, nickname)` | 刊登者標記已尋回；認領者驗證通過後確認拿回 |
| tasks | `create_task(...)`、`list_tasks(...)`、`accept_task(task, nickname)`、`complete_task(...)`、`cancel_task(...)` | 任務流程與權限 |
| events | `create_event(...)`、`list_events(events, category, keyword, only_upcoming)`、`toggle_interest(event, nickname)` | 活動 |

### 12.3 私訊與防詐

| 函式 | 用途 |
|---|---|
| `open_thread(threads, target_type, target, peer, claim_answers)` | 開啟或取得討論串；不能對自己開 |
| `get_threads_for_user`、`is_participant`、`other_person` | 沙盒權限 |
| `send_message(thread, sender, text, kind)` | 附加訊息（自動清理、≤300 字） |
| `propose_meetup`、`confirm_meetup`、`verify_claim`、`confirm_received` | 面交、驗證、確認拿回 |
| `too_fast(thread, sender, minute)`、`report_count(reports, nickname)` | 洗版限制、被檢舉人數 |
| `create_report`、`is_blocked`、`block_user`、`peers_of_target` | 檢舉、封鎖、聯絡人清單 |

### 12.4 AI 能力層（ai_helper）

| 函式 | 用途 |
|---|---|
| `call_llm(system_prompt, user_text)`、`ask_json(...)` | 呼叫 AI（失敗回傳 None，原因記在 `LAST_STATUS`）；JSON 解析＋快取 |
| `test_connection()`、`ai_config_summary()`、`build_request()`、`explain_http_error()` | 連線診斷 |
| `detect_sensitive(text)`、`mask_sensitive(text)`、`detect_scam_risk(text)` | AI-3 隱私、防詐 |
| `parse_form_text(text, form_type)`、`suggest_tags(text, kind)` | AI-1 |
| `smart_matches(item, items)`（主要入口）、`rerank_matches`、`make_match_reason` | AI-2 |
| `make_verify_questions(item)` | AI-5 |
| `check_task_rules(title, description)`、`rule_check_task(text)` | AI-6 |
| `recommend_events(events, interest_text)` | AI-7 |
| `suggest_meetup(target_type, target, thread)`、`quick_replies(thread, me)` | AI-4 |

### 12.5 地圖與遊戲化

| 檔案 | 函式 | 用途 |
|---|---|---|
| campus_map | `location_to_zone`、`build_zone_infos`、`build_map_args`、`search_zones`、`items_in_zone` | 地圖資料 |
| map_component | `squirrel_map(args, key)` | 顯示地圖並回傳點選區域 |
| squirrel | `get_profile`、`move_to`、`explore_reward`、`add_pinecones(..., giver)`、`total_pinecones`、`earned_pinecones` | 位置與松果帳本 |
| squirrel | `help_reward_problem(ledger, users, giver, receiver, now)`、`account_age_hours` | 防灌分 |
| squirrel | `get_badges`、`leaderboard`、`squirrel_svg`、`profile_svg`、`svg_to_img` | 徽章、排行、繪圖 |
| quests | `do_checkin`、`treasure_zones`、`collect_treasure`、`today_quests`、`claim_quest`、`claim_badge`、`bump` | 任務系統 |
| shop | `buy_item`、`buy_fur`、`equip`、`unequip`、`try_on`、`fitting_cost`、`buy_bundle`、`daily_deal` | 商店 |

---

## 13. 測試與驗收

| 類型 | 方式 | 目前結果 |
|---|---|---|
| 自動測試 | `python tests/test_core.py`（權限、狀態、配對、AI 輸出驗證、資安、防灌分、任務、商店） | 56 項全過（2026-12-07） |
| AI 連線 | `python check_ai.py` | 待設定 Azure 後實測 |
| 規則 vs AI | `python ai_eval.py` → `docs/ai-eval-result.md` | 規則 9/17；AI 待實測 |
| 畫面 | 依 `docs/demo-script.md` 用兩個瀏覽器完整走一遍 | 每次改版後人工確認 |

**完成定義**：自動測試全過、`check_ai.py` 成功、Demo 腳本完整演練 3 次且 ≤3 分鐘、`.env` 未上傳。

---

## 14. 風險與備案

| 風險 | 備案 |
|---|---|
| 現場網路或 AI 失敗 | 自動退回規則版（側邊欄顯示原因）；備用影片 |
| Azure 學生方案無法部署模型（區域、配額） | 換區域或換 mini 模型；或 `openai_compatible` 備案；或向主辦／助教詢問比賽提供的資源 |
| AI 回答不穩定 | Demo 前演練確認；不穩就只演水壺主線 |
| 時間不夠 | 不再加新功能；只修 bug、練 Demo、補第 2 章 |
| 評審質疑「只是檢索」 | `docs/why-ai.md` 三層回答＋`ai_eval.py` 實測數字＋「規則沒找到、AI 找到」現場畫面 |

---

## 15. Demo 與評審問答

- Demo 腳本：`docs/demo-script.md`
- 為什麼需要 AI：`docs/why-ai.md`
- 其他常見問題：個資（第 6 章）、詐騙與資安（第 6 章）、松果會不會被刷（第 6、7 章）、資料是否真實（第 10 章：全部虛構）

---

## 附錄 A：收到的回饋與回應

**助教本人的意見**

> 想法與校園有關，並且可以協助失主並動員中大森友會協助也不錯，我初步看起來AI好像只有在檢索的部分，技術上可能比較簡單，甚至可以直接用演算法，比AI快很多，可以想想技術上可以怎麼更好，資料可以都用模擬的就好，私訊功能也要注意獨立沙盒、詐騙、資安問題

| 助教的意見 | 我們的回應 |
|---|---|
| AI 好像只有檢索，可以直接用演算法 | 規則與 AI 分工（第 5.1 節）；AI 改做語意判斷（AI-2 可找回規則漏掉的配對）；`ai_eval.py` 實測對照 |
| 資料可以用模擬的 | 全部示範資料為虛構，由 `seed_data.py` 產生 |
| 私訊注意獨立沙盒、詐騙、資安 | 第 6 章：每串獨立檔＋參與者檢查、防詐偵測、連結不可點、HTML 注入防護、洗版限制、新帳號與被檢舉警示、檢舉封鎖 |

**「僅供參考」的評審回饋**（非助教本人）：範圍與主線、需求證據、配對規則、交叉引用、安全治理、並行寫入等建議，
已依時間取捨處理，對應紀錄見 `docs/spec-changes.md`；第 2.2 節訪談仍待補。
