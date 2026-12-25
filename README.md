# Morning Brief — B2–C1 英語晨間精讀 PWA

專為 B2–C1 英語學習者設計的晨間微學習網站（支援安裝為手機／平板 **PWA 全螢幕 App**），套用 `#F4F0E2`（40%）、`#F4BAA3`（25%）、`#A6C8E2`（20%）、`#619DC6`（15%）四色配色，並搭配每週一、三、五自動更新的 **GitHub Actions + Gemini API + 免費 AI 語音（edge-tts）** 流程。

## 目錄結構

```text
MorningBrief/
├── .github/workflows/
│   └── update_brief.yml   # 每週一、三、五早上 06:30（台灣時間）自動更新排程
├── scripts/
│   ├── update_brief.py    # 抓取新聞、呼叫 Gemini 產生教材與生成 MP3
│   └── requirements.txt   # Python 套件清單
├── assets/
│   ├── images/            # 固定 3 張主題封面插畫 + icon-192.png / icon-512.png
│   └── audio/             # 當期 AI 主播與單字 MP3 音檔（自動覆蓋舊檔）
├── index.html             # 網站主程式（手機／平板自適應）
├── data.json              # 當期 3 篇閱讀、跟讀標記、單字與測驗資料
├── manifest.json          # PWA 應用程式設定檔（名稱、配色、圖示、全螢幕模式）
├── sw.js                  # PWA Service Worker（網路優先，確保每週更新即時呈現）
└── README.md              # 專案說明文件
```

## 部署至 GitHub Pages

> **重要提醒**：GitHub 免費帳號的 GitHub Pages 需將 Repo 設為 **Public（公開）**。你的 `GEMINI_API_KEY` 存放在 GitHub Secrets 中，設為 Public 也不會外洩金鑰。

1. **將 Repo 設為公開（若目前為 Private）**
   - 進入 Repo → **Settings** → **General** → 滑到最下方 **Danger Zone** → **Change repository visibility** → 選擇 **Change to public**。
2. **啟用 GitHub Pages**
   - 在 Repo 的 **Settings** → 左側選單 **Pages**。
   - **Source** 維持 **Deploy from a branch**。
   - **Branch** 選擇 **`main`**、資料夾選擇 **`/ (root)`** → 點 **`Save`**。
3. **取得正式網址**
   - 等待約 1–2 分鐘重新整理 **Pages** 頁面，上方即會顯示你的網站網址：
     `https://<你的帳號>.github.io/MorningBrief/`

## 每週一、三、五自動更新與刪除舊內容

1. 前往 **Settings → Secrets and variables → Actions → New repository secret**：
   - **Name**：`XXX_API_KEY`
   - **Secret**：貼上 Google AI Studio 申請的金鑰
2. **Actions** 排程會於台灣時間每週一（科技）、週三（教育）、週五（國際情勢）早上 **06:30** 自動執行：
   - 抓取最新新聞（BBC、CNN、Times Higher Education、The Economist RSS）
   - 呼叫 Gemini API（預設 `gemini-3.5-flash-lite`）生成短篇閱讀、跟讀標記、3 個精選單字與 3 題測驗，寫入 `data.json`
   - 使用免費 `edge-tts` 生成新的英式男女聲 MP3，**直接覆蓋** `assets/audio/` 內的舊檔並刪除多餘的過期音檔
   - 自動 Commit 並觸發 **GitHub Pages** 重新部署上線
3. 隨時可在 **Actions** 分頁點選 **Run workflow** 手動試跑。
4. 3 張主題封面插畫固定不變，不需手動更換。
