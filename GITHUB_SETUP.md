# GitHub 設置指南

## 1. 建立 GitHub Repository

1. 前往 [GitHub](https://github.com) 建立新 repository
2. Repository 名稱建議: `geo-rag-api`
3. 選擇 Public 或 Private
4. **不要**勾選 "Initialize this repository with README"

## 2. 推送到 GitHub

```bash
# 替換 YOUR_USERNAME 為您的 GitHub 使用者名稱
git remote set-url origin https://github.com/YOUR_USERNAME/geo-rag-api.git

# 推送到 GitHub
git push -u origin main
```

## 3. 設置 GitHub Pages (可選)

如需啟用文檔網站：

```bash
# 切換到 gh-pages 分支
git checkout -b gh-pages
git push -u origin gh-pages
```

## 4. 設置 GitHub Actions (可選)

建立 `.github/workflows/ci.yml`：

```yaml
name: CI

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    services:
      postgres:
        image: postgis/postgis:14-3.2
        env:
          POSTGRES_PASSWORD: test
          POSTGRES_DB: test
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: 3.9
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
        pip install -r data/scripts/requirements.txt
    
    - name: Run tests
      run: |
        python -m pytest
      env:
        DATABASE_URL: postgresql://postgres:test@localhost:5432/test
```

## 5. 發布 Release (可選)

```bash
# 建立標籤
git tag -a v1.0.0 -m "First release"

# 推送標籤
git push origin v1.0.0
```

## 專案結構檢查

確認以下檔案已包含：

```
geo-rag-api/
├── .gitignore              ✓
├── LICENSE                  ✓
├── README.md               ✓
├── requirements.txt         ✓
├── docker-compose.yml       ✓
├── .env                    ✓ (記得更新為實際值)
├── app/                    ✓
├── data/                   ✓
├── sql/                    ✓
└── docker-setup.md          ✓
```

## 後續步驟

1. 更新 `.env` 中的資料庫連線資訊
2. 在 GitHub 設置 Secrets (如果使用 CI/CD)
3. 邀請協作者加入專案
4. 設置 Project Boards 進行任務管理
