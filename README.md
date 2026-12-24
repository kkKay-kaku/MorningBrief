# Morning Brief — B2–C1 英語晨間精讀網站

這是一份已完成拆檔的靜態網站專案，套用 `#F4F0E2`（40%）、`#F4BAA3`（25%）、`#A6C8E2`（20%）、`#619DC6`（15%）四色配色，並內建 3 篇示範內容、3 幅插畫與 12 段 AI 英式語音 MP3（3 篇主音檔＋9 個單字例句音檔）。

## 目錄結構

```text
morning-brief/
├── index.html          # 網站主程式（手機／平板自適應）
├── data.json           # 當期 3 篇內容、跟讀標記、單字與測驗資料
├── netlify.toml        # Netlify 部署與快取設定
├── README.md           # 部署與更新說明
└── assets/
    ├── images/         # 當期封面插畫（3 張）
    └── audio/          # 當期 AI 主播與單字 MP3 音檔（12 個）
```

## 快速部署方式

### 方式一：Netlify Drop 直接拖曳上線（最快）
1. 將這個 ZIP 解壓縮，取得 `morning-brief/` 資料夾。
2. 前往 [Netlify Drop](https://app.netlify.com/drop) 並登入帳號。
3. 直接將整個 `morning-brief/` 資料夾拖進網頁，約 30 秒即可取得正式網址。

### 方式二：GitHub + Netlify 自動部署
1. 在 GitHub 建立一個新的 Repository（例如 `morning-brief`）。
2. 將 `morning-brief/` 資料夾內的**所有檔案**上傳到該 Repository 根目錄並 Commit。
3. 登入 Netlify → 點選 **Add new site → Import an existing project** → 連結 GitHub 並選擇該 Repo。
4. Publish directory 保持 `.`（`netlify.toml` 已設定好），按下 **Deploy site** 即可上線。

## 每週一、三、五更新與刪除舊內容

1. 更新 `data.json` 內對應集數（`mon-tech`、`wed-edu`、`fri-global`）的標題、內文、跟讀標記、3 個精選單字與 3 題選擇題。
2. 將新的封面圖與 MP3 音檔**直接覆蓋** `assets/images/` 與 `assets/audio/` 中的同名檔案（並刪除前一輪不再使用的舊檔案）。
3. 若使用 GitHub + Netlify，只要 push 更新後的檔案，Netlify 就會自動重新部署，讓網站只保留最新當期內容。
4. 在「推播排程」分頁點選「模擬更新：清除舊進度與作答」，可重設裝置端 `localStorage` 的舊學習紀錄。

## 注意事項
- `index.html` 會透過 `fetch('./data.json')` 載入當期資料，因此建議直接部署至 Netlify／GitHub Pages，或在本機使用 VS Code Live Server、`python3 -m http.server` 等靜態伺服器預覽（直接雙擊 `file://` 開啟可能會被瀏覽器阻擋讀取 `data.json`）。
