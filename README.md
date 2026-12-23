# Web App Design 5 — Deployment Lab

Harbor Hotel | Flask + PostgreSQL 飯店訂房系統

## 1. 功能

- 首頁 `/`：從 PostgreSQL 的 `"BookOrder"` 讀取入住日期、退房日期、訂房人與房號，顯示訂房清單。
- 新增訂房 `POST /book`：表單包含 check_in、check_out、name、phone、room；驗證日期與欄位後，透過參數化 SQL 寫入資料庫並返回首頁。
- 資料庫使用 `DATABASE_URL` 連線；機密資訊由環境變數設定，不上傳 GitHub。
- 使用 Dockerfile 可選擇 Lab B 部署。

這是課堂示範系統，使用虛構的顧客資料，不提供付款、登入或房間庫存/重複訂房管理。

## 2. 專案結構

```text
hotel-deployment/
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
├── .dockerignore
├── Dockerfile
├── hotel.sql
├── README.md
├── templates/
│   └── index.html
├── static/
│   └── styles.css
└── tests/
    └── test_app.py
```

## 3. 本機測試（Windows PowerShell）

先安裝 Python 3、PostgreSQL 和 pgAdmin 4，並在終端機進入解壓縮後的 `hotel-deployment` 資料夾。

1. 在 pgAdmin 新增名為 `hotel` 的本機資料庫，對該資料庫開啟 Query Tool，載入並執行 `hotel.sql`。
2. 建立 Python 虛擬環境、安裝套件及複製環境變數範本：

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.venv\Scripts\python.exe -c "import secrets; print(secrets.token_hex(32))"
```

3. 編輯本機 `.env`：將 DATABASE_URL 改為自己的本機 PostgreSQL 連線字串，將 SECRET_KEY 改為上一步生成的隨機值。勿將 .env 上傳 GitHub 或分享。
4. 啟動 Flask：

```powershell
.venv\Scripts\python.exe -m flask --app app run
```

5. 開啟 http://localhost:5000，應該看到資料庫中的示範訂單。新增一筆虛構訂房後，應出現成功訊息及新資料。
6. 在 pgAdmin 執行：

```sql
SELECT check_in_date, check_out_date, booker_name, booker_phone, booked_rooms
FROM "BookOrder";
```

### 自動化測試

```powershell
.venv\Scripts\python.exe -m unittest discover -s tests -v
```

已執行 4 項自動化測試並通過：首頁顯示、訂房 INSERT、日期驗證、缺少欄位。測試採用 mock 資料庫連線，並非真正的 PostgreSQL 整合測試。請另外完成上述實際資料庫測試。

## 4. GitHub repository

先在 GitHub 建立一個空白 repository（不要自動加入 README 或 .gitignore），再執行：

```bash
git init
git add .
git status
git commit -m "First deploy"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
git push -u origin main
```

將 YOUR_USERNAME 與 YOUR_REPO 改成自己的 GitHub 帳號與 repository 名稱。git status 必須確認 .env 未被列為待提交檔案，只有 .env.example 可以提交。不要上傳任何真實密碼。

## 5. Lab A — Render 部署

### 建立 PostgreSQL

1. 登入 Render，選擇 New → Postgres。
2. Name、Database、User 設為 hotel（若介面允許填寫），Region 選 Singapore，Instance Type 選 Free。
3. 建立完成，在 Connect 查看 External Database URL 及 Internal Database URL。
4. 於 pgAdmin Register → Server：名稱填 Render，從 External URL 填寫 Host、Port（5432）、Database（hotel）、Username、Password；SSL mode 選 require。使用完整主機名，不使用 IP。
5. 成功連線後，開啟 Render 的 hotel 資料庫，使用 Query Tool 開啟並執行 `hotel.sql`，再執行 `SELECT * FROM "BookOrder";` 確認資料。
6. 若要搬移既有本機資料，可依教材用 pgAdmin Backup 產生 Plain SQL（不保存 Owner 與 Privileges），再還原到 Render；此專案的 hotel.sql 已包含示範資料。

### 建立 Web Service

Render 選 New → Web Service，連接 GitHub repository，設定：

| Setting | Value |
|---|---|
| Platform | Render Web Service |
| Language | Python 3 |
| Branch | main |
| Region | Singapore |
| Instance Type | Free |
| Build Command | `pip install -r requirements.txt` |
| Start Command | `gunicorn app:app` |

在 Environment 新增兩個變數（README 僅列出名稱，不放實際值）：

| Environment variable | Purpose |
|---|---|
| DATABASE_URL | Render PostgreSQL 的 Internal Database URL |
| SECRET_KEY | 隨機生成的 Flask secret key |

部署後確認 Deploys 顯示 Live，再開啟 Render 提供的 HTTPS 網址，確認首頁顯示 PostgreSQL 資料，並在網站新增訂房後使用 pgAdmin 查詢是否寫入。

依教材，自由方案的服務可能休眠，資料庫也有使用期限；提交前確認方案與網址仍有效。

## 6. Lab B — Docker（選做）

Dockerfile 已包含 Python 3.12、requirements.txt、Gunicorn 與 PORT 綁定。

本機測試（使用可由容器連線的 PostgreSQL URL，例如雲端 External URL 或 Docker Desktop 的 host.docker.internal）：

```bash
docker build -t myflaskapp .
docker run --rm -p 8000:8000 --env-file .env myflaskapp
```

開啟 http://localhost:8000。

Render 上建立另一個 Web Service，使用相同 repo，選 Language: Docker、Instance Type: Free、Region: Singapore，新增相同名稱的兩個環境變數。Render 將依 Dockerfile 建置與啟動服務。

## 7. 提交清單（Lab Deliverables）

| 教材要求 | 狀態 |
|---|---|
| Flask + PostgreSQL 原始碼與訂房表單 | 已提供 |
| app.py、requirements.txt、.env.example、.gitignore | 已提供 |
| README：平台、Build/Start、載入資料庫方式、環境變數名稱 | 已提供 |
| hotel.sql | 已提供（示範資料） |
| GitHub repository URL | 待本人上傳後填入 |
| Render 公開 HTTPS URL | 待本人部署成功後填入 |
| Render Deploys 顯示 Live 的截圖 | 待實際部署後擷取 |
| pgAdmin 連接 Render 的截圖 | 待實際連線後擷取 |
| Lab B Dockerfile（選做） | 已提供，尚未在 Render 驗證 |

填寫實際網址後提交：

- Public app URL：
- GitHub repository URL：

截圖時請遮蔽任何資料庫密碼、連線 URL、SECRET_KEY 與個人資訊。以上兩張截圖及公開網址必須來自真實部署，不可用示意圖替代。
