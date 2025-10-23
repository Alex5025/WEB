# Scrapy 爬蟲專案

這是一個使用 Scrapy 框架建立的網路爬蟲專案。

## 專案結構

```
myspider/
├── scrapy.cfg          # 部署配置檔案
├── myspider/           # 專案的Python模組，你會在這裡加入程式碼
│   ├── __init__.py
│   ├── items.py        # 專案item檔案
│   ├── middlewares.py  # 專案middlewares檔案
│   ├── pipelines.py    # 專案pipelines檔案
│   ├── settings.py     # 專案設定檔案
│   └── spiders/        # 爬蟲目錄
│       ├── __init__.py
│       ├── example.py  # 範例爬蟲
│       └── quotes.py   # 名言爬蟲
```

## 安裝需求

確保已安裝 Scrapy：

```bash
brew install scrapy
```

## 使用方法

### 1. 進入專案目錄

```bash
cd myspider
```

### 2. 執行爬蟲

執行名言爬蟲：

```bash
scrapy crawl quotes
```

將結果儲存為 JSON 檔案：

```bash
scrapy crawl quotes -o quotes.json
```

將結果儲存為 CSV 檔案：

```bash
scrapy crawl quotes -o quotes.csv
```

### 3. 檢視爬蟲清單

```bash
scrapy list
```

### 4. 測試爬蟲

使用 Scrapy shell 測試選擇器：

```bash
scrapy shell "https://quotes.toscrape.com"
```

## 爬蟲說明

### quotes.py

這個爬蟲會爬取 https://quotes.toscrape.com 網站上的名言，包括：

- 名言內容
- 作者
- 標籤

爬蟲會自動跟隨分頁連結，爬取所有頁面的內容。

### example.py

這是一個基本的範例爬蟲模板，可以用來開發新的爬蟲。

## 建立新爬蟲

```bash
scrapy genspider <爬蟲名稱> <網域>
```

例如：

```bash
scrapy genspider myblog myblog.com
```

## 專案配置

主要的配置檔案是 `settings.py`，包含了：

- 爬蟲延遲設定
- User-Agent 設定
- Robots.txt 遵循設定
- 管道配置等

## 進階功能

- **Items**: 在 `items.py` 中定義資料結構
- **Pipelines**: 在 `pipelines.py` 中處理爬取的資料
- **Middlewares**: 在 `middlewares.py` 中自訂請求/回應處理

## 注意事項

1. 遵守網站的 robots.txt 檔案
2. 設定適當的爬取延遲，避免對目標網站造成過大負載
3. 尊重網站的使用條款

## 更多資源

- [Scrapy 官方文件](https://docs.scrapy.org/)
- [Scrapy 教學](https://docs.scrapy.org/en/latest/intro/tutorial.html)
