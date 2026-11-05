# threads-cli

用 Rust 打造的 Threads CLI 工具，直接在終端機管理 Meta Threads 平台內容。

## 功能

- **OAuth 2.0 認證** — 本地 HTTPS 回調自動完成授權，手動貼 URL 作為 fallback，自動刷新 Token
- **草稿管理** — Markdown + YAML frontmatter 撰寫草稿
- **發布貼文** — 文字、圖片貼文，發布前可預覽與確認
- **多貼文串** — `---` 分隔多篇貼文，自動串連發布
- **數據查詢** — 貼文列表、回覆、洞察數據（views / likes / replies / reposts / quotes）
- **個人檔案** — 使用者名稱、簡介、追蹤者數量
- **排程發文** — 預約未來時間發布
- **自我更新** — `threads-cli update` 一鍵升級至最新版本

## 安裝

### 一鍵安裝（macOS / Linux）

```bash
curl -fsSL https://raw.githubusercontent.com/pukpuklouis/threads-cli/main/install.sh | sh
```

支援 `INSTALL_DIR` 環境變數自訂安裝路徑（預設 `~/.local/bin`）。

### 從原始碼建構

需要 Rust 1.70+ 和 Cargo。

```bash
git clone https://github.com/pukpuklouis/threads-cli.git
cd threads-cli
cargo build --release
```

編譯後的執行檔位於 `target/release/threads-cli`。

```bash
# 複製到 PATH
cp target/release/threads-cli /usr/local/bin/
```

## 設定

### 1. 建立 Meta 應用程式

前往 [Meta for Developers](https://developers.facebook.com/) 建立 Threads 應用程式，取得 **Threads Client ID** 和 **Threads Secret**。

在應用程式的 Threads API 設定中，加入以下 OAuth Redirect URI：

```
https://localhost:8420/callback
```

### 2. 安裝本地 CA（推薦）

```bash
threads-cli setup
```

此命令會產生本地 Certificate Authority 並安裝到系統信任 store，讓 OAuth 登入流程全自動完成（瀏覽器授權後自動接收 callback，無需手動複製 URL）。

- **macOS** — 安裝到 Keychain（需要 sudo）
- **Linux** — 安裝到 `/usr/local/share/ca-certificates/`（需要 sudo）
- **Windows** — 安裝到 Root certificate store（需要管理員權限）

> 如果略過此步驟，`threads-cli auth login` 會自動 fallback 到手動貼 URL 模式。

### 3. 登入

```bash
threads-cli auth login
```

首次登入會提示輸入 App ID 和 App Secret，之後開啟瀏覽器完成授權。Token 安全儲存在 `~/.threads-cli/config.json`（權限 0600）。

## 使用方式

### 認證管理

```bash
threads-cli auth login    # OAuth 登入
threads-cli auth logout   # 登出
threads-cli auth status   # 查看認證狀態
```

### 草稿管理

```bash
threads-cli draft new "我的貼文"   # 建立新草稿
threads-cli draft list             # 列出所有草稿
threads-cli draft delete <檔案>    # 刪除草稿
```

草稿是 Markdown 檔案，支援 YAML frontmatter：

```markdown
---
title: "我的貼文"
image: "https://example.com/photo.jpg"
alt: "圖片描述"
created: "2026-04-11T10:00:00Z"
---

這是貼文內容（最多 500 字元）
```

### 發布貼文

```bash
threads-cli publish draft.md           # 發布（需確認）
threads-cli publish draft.md --yes     # 跳過確認
threads-cli publish draft.md --dry-run # 預覽但不發布
```

發布後草稿會自動歸檔到 `~/.threads-cli/archive/`。

### 發布多貼文串

建立一個以 `---` 分隔的檔案：

```
第一篇貼文的內容

---

第二篇貼文的內容
![圖片描述](https://example.com/img.jpg)

---

第三篇貼文的內容
```

```bash
threads-cli thread thread.md
```

每篇貼文會依序發布，自動以 `reply_to_id` 串連，貼文間隔 1 秒以避免速率限制。

### 查看貼文

```bash
threads-cli posts list              # 最近 5 則貼文
threads-cli posts list --limit 10   # 最近 10 則貼文
threads-cli posts list --since 2026-04-01  # 篩選日期
threads-cli posts get <ID或URL>      # 查看單一貼文
threads-cli posts replies <ID>       # 查看回覆
```

### 個人檔案與洞察

```bash
threads-cli profile          # 顯示個人檔案
threads-cli insights <ID>    # 顯示貼文洞察數據
```

### 排程發文

```bash
threads-cli schedule draft.md "2026-04-12 09:00:00"
```

### 自我更新

```bash
threads-cli update    # 檢查最新版本並升級
```

自動從 GitHub Releases 下載最新版 binary 並替換目前執行檔。支援 macOS / Linux（amd64 / arm64）。

## 設定檔

設定檔位於 `~/.threads-cli/config.json`，可透過環境變數 `THREADS_CLI_CONFIG_DIR` 自訂路徑。

本地 CA 憑證儲存在 `~/.threads-cli/ca.pem` 和 `~/.threads-cli/ca-key.pem`。

## 技術架構

| 元件 | 技術 |
|------|------|
| CLI 框架 | clap 4 |
| 非同步執行 | tokio |
| HTTP 客戶端 | reqwest（rustls-tls） |
| 序列化 | serde + serde_json |
| 終端表格 | comfy-table |
| 終端色彩 | colored |
| OAuth HTTPS | rcgen + tokio-rustls + rustls |
| 日期時間 | chrono |

## 授權

MIT License
