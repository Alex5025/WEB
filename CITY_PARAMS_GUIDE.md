# 城市參數爬蟲使用指南

## 📍 如何傳入城市參數

### 1. 基本用法

```bash
# 使用預設城市 (taipei)
scrapy crawl example

# 指定特定城市
scrapy crawl example -a city=taichung
scrapy crawl example -a city=tokyo
scrapy crawl example -a city=seoul
```

### 2. 城市天氣爬蟲

```bash
# 爬取台北天氣
scrapy crawl city_weather -a city=taipei

# 爬取台中天氣
scrapy crawl city_weather -a city=taichung

# 爬取東京天氣
scrapy crawl city_weather -a city=tokyo

# 儲存結果到檔案
scrapy crawl city_weather -a city=shanghai -o shanghai_weather.json
```

### 3. 支援的城市列表

#### 台灣城市
- taipei (台北)
- taichung (台中)
- kaohsiung (高雄)
- tainan (台南)

#### 國際城市
- tokyo (東京)
- osaka (大阪)
- seoul (首爾)
- shanghai (上海)
- beijing (北京)

### 4. 參數傳遞原理

#### 在爬蟲中接收參數
```python
def __init__(self, city=None, *args, **kwargs):
    super(ExampleSpider, self).__init__(*args, **kwargs)
    self.city = city or "taipei"  # 預設值
```

#### 命令列傳遞
```bash
scrapy crawl 爬蟲名稱 -a 參數名=參數值
```

#### 多個參數
```bash
scrapy crawl example -a city=tokyo -a date=2025-10-22 -a lang=en
```

### 5. 實際測試範例

```bash
# 測試不同城市
scrapy crawl example -a city=taipei -o taipei_data.json
scrapy crawl example -a city=tokyo -o tokyo_data.json
scrapy crawl example -a city=seoul -o seoul_data.json

# 檢視結果
cat taipei_data.json
cat tokyo_data.json
```

### 6. 程式碼結構

```python
class ExampleSpider(scrapy.Spider):
    name = "example"
    
    def __init__(self, city=None, *args, **kwargs):
        super(ExampleSpider, self).__init__(*args, **kwargs)
        
        # 處理城市參數
        self.city = city or "taipei"
        
        # 根據城市動態設定 URL
        self.start_urls = [f"https://example.com/city/{self.city}"]
        
        # 記錄資訊
        self.logger.info(f"爬取城市: {self.city}")

    def parse(self, response):
        # 在解析中使用城市參數
        yield {
            'city': self.city,
            'data': '爬取的資料...'
        }
```

### 7. 進階技巧

#### 參數驗證
```python
VALID_CITIES = ['taipei', 'tokyo', 'seoul', 'shanghai']

def __init__(self, city=None, *args, **kwargs):
    super().__init__(*args, **kwargs)
    
    if city and city not in VALID_CITIES:
        raise ValueError(f"不支援的城市: {city}")
    
    self.city = city or "taipei"
```

#### 環境變數
```bash
export DEFAULT_CITY=tokyo
scrapy crawl example
```

```python
import os

def __init__(self, city=None, *args, **kwargs):
    super().__init__(*args, **kwargs)
    self.city = city or os.getenv('DEFAULT_CITY', 'taipei')
```

### 8. 錯誤處理

```python
def __init__(self, city=None, *args, **kwargs):
    super().__init__(*args, **kwargs)
    
    try:
        self.city = city.lower() if city else "taipei"
        self.logger.info(f"設定城市: {self.city}")
    except AttributeError:
        self.logger.error("城市參數格式錯誤")
        self.city = "taipei"
```

## 🚀 快速開始

1. 測試基本功能：
```bash
cd myspider
scrapy crawl example -a city=taipei
```

2. 查看可用爬蟲：
```bash
scrapy list
```

3. 開始自訂您的城市爬蟲！