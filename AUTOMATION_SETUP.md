# Morning Brief 自動化更新設定指南（GitHub Actions + Gemini API + 免費語音）

這包檔案讓你不用每次在平板上手動上傳 MP3：每週一、三、五早上 **06:30（台灣時間）**，GitHub Actions 會自動抓取最新新聞、呼叫 **Gemini API** 產生 B2–C1 精讀／跟讀／3 個單字／3 題測驗，並使用免費的 **edge-tts** 生成新的英式主播與單字 MP3 覆蓋舊檔，接著自動觸發 **Netlify** 重新部署。

## 步驟一：將 3 個檔案放進你的 GitHub Repo

平板網頁版同樣用「**在檔名打斜線 `/` 自動建資料夾**」的方式新增即可（**Add file → Create new file**）：

1. 檔名輸入：`.github/workflows/update_brief.yml`（貼上本包內同名檔案內容）→ **Commit changes**
2. 檔名輸入：`scripts/requirements.txt`（貼上內容）→ **Commit changes**
3. 檔名輸入：`scripts/update_brief.py`（貼上內容）→ **Commit changes**

## 步驟二：申請並設定 `GEMINI_API_KEY`（安全存放，絕不公開）

1. 前往 [Google AI Studio](https://aistudio.google.com/apikey) 並登入你的 Google 帳號。
2. 點選 **Create API key**，複製產生出來的金鑰（以 `AIza...` 開頭）。
3. 回到你的 GitHub Repo → **Settings** → 左側選單 **Secrets and variables → Actions**。
4. 點選 **New repository secret**：
   - **Name** 填入：`GEMINI_API_KEY`
   - **Secret** 貼上剛剛複製的金鑰
   - 按下 **Add secret**。

## 步驟三：立即手動測試一次

1. 點進 Repo 上方的 **Actions** 分頁。
2. 左側點選 **Update Morning Brief (Mon / Wed / Fri)**。
3. 點右側的 **Run workflow** → 選擇想測試的主題（例如 `mon-tech`）→ 按 **Run workflow**。
4. 等待約 1–2 分鐘跑出綠色勾勾，回到 Repo 首頁就會看到 `data.json` 與 `assets/audio/` 自動更新完成，Netlify 也會跟著自動重新部署上線！

## 小補充
- **圖片固定不用換**：腳本只更新 `data.json` 和 `assets/audio/`，不會更動你上傳好的 3 張封面圖。
- **舊音檔自動刪除**：每次更新都會直接覆蓋對應的 `<slot>.mp3` 與 `<slot>-vocab-1~3.mp3`，不會讓空間越堆越大。
- **若想更換模型**：預設使用 `gemini-2.5-flash`（速度快且免費額度充足），未來如需調整可直接在 `scripts/update_brief.py` 修改 `GEMINI_MODEL`。
