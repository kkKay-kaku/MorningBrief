# Morning Brief PWA 升級包安裝說明

這個升級包內含：
- `manifest.json`（放進 Repo 根目錄）
- `sw.js`（放進 Repo 根目錄）
- `assets/images/icon-192.png`（放進 `assets/images/`）
- `assets/images/icon-512.png`（放進 `assets/images/`）

## 步驟一：上傳 4 個檔案到 GitHub Repo
1. 在 Repo **根目錄** 新增／上傳 `manifest.json` 與 `sw.js`。
2. 點進 **`assets/images/`** → **Add file → Upload files** → 上傳 `icon-192.png` 與 `icon-512.png`。

## 步驟二：在 `index.html` 貼上兩小段程式碼
打開 GitHub 上的 `index.html` → 點右上角鉛筆圖示（Edit）：

1. 在 **`</head>`** 的上方，貼上這 4 行：
```html
  <link rel="manifest" href="./manifest.json" />
  <meta name="theme-color" content="#619DC6" />
  <link rel="apple-touch-icon" href="./assets/images/icon-192.png" />
  <meta name="apple-mobile-web-app-capable" content="yes" />
```

2. 在 **`</body>`** 的上方，貼上這段註冊 Service Worker 的程式碼：
```html
  <script>
    if ('serviceWorker' in navigator) {
      window.addEventListener('load', () => {
        navigator.serviceWorker.register('./sw.js').catch(() => {});
      });
    }
  </script>
```

3. 點 **`Commit changes`**，等 Netlify 約 30 秒重新部署完成。

## 步驟三：安裝成平板／手機 App
- **Android 平板／手機（Chrome）**：重新整理 Netlify 網址後，點右上角選單 `⋮` → 就會出現 **「安裝應用程式」**（Install app），不再只是一般捷徑！
- **iPad／iPhone（Safari）**：點分享按鈕 → **「加入主畫面」**，開啟後一樣會隱藏網址列，呈現全螢幕 App 介面與咖啡杯書本圖示。
