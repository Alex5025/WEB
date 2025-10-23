# 多執行緒爬蟲架構設計文件

## 專案概述

本專案設計一個高效的多執行緒爬蟲系統，用於處理 10,000 個網站的爬取任務。

### 核心需求
- **總網站數量**: 10,000 個
- **執行緒數量**: 5 個
- **每執行緒負責**: 2,000 個網站
- **批次更新**: 每爬完 10 個網站進行一次資料庫更新
- **背景執行**: 所有執行緒在背景並行執行

## 系統架構設計

### 1. 整體架構圖

```mermaid
graph TB
    A[主程式 Main Process] --> B[任務分配器 Task Distributor]
    B --> C[執行緒 1<br/>2000 網站]
    B --> D[執行緒 2<br/>2000 網站]
    B --> E[執行緒 3<br/>2000 網站]
    B --> F[執行緒 4<br/>2000 網站]
    B --> G[執行緒 5<br/>2000 網站]
    
    C --> H[連線池 1<br/>max_connections=20]
    D --> I[連線池 2<br/>max_connections=20]
    E --> J[連線池 3<br/>max_connections=20]
    F --> K[連線池 4<br/>max_connections=20]
    G --> L[連線池 5<br/>max_connections=20]
    
    H --> M[批次處理器 1<br/>每10個網站]
    I --> N[批次處理器 2<br/>每10個網站]
    J --> O[批次處理器 3<br/>每10個網站]
    K --> P[批次處理器 4<br/>每10個網站]
    L --> Q[批次處理器 5<br/>每10個網站]
    
    M --> R[(資料庫連線池<br/>Database Pool)]
    N --> R
    O --> R
    P --> R
    Q --> R
    
    R --> S[(MySQL/PostgreSQL<br/>資料庫)]
```

### 2. 資料流程圖

```mermaid
sequenceDiagram
    participant MP as 主程式
    participant TD as 任務分配器
    participant T1 as 執行緒1
    participant CP as 連線池
    participant BP as 批次處理器
    participant DB as 資料庫池
    
    MP->>TD: 載入10000個網站URL
    TD->>T1: 分配2000個網站
    
    loop 每個網站
        T1->>CP: 請求HTTP連線
        CP->>T1: 返回連線物件
        T1->>T1: 爬取網站資料
        T1->>BP: 添加到批次緩存
        
        alt 達到10個網站
            BP->>DB: 請求資料庫連線
            DB->>BP: 返回DB連線
            BP->>DB: 批次插入資料
            BP->>BP: 清空緩存
        end
    end
    
    T1->>MP: 回報執行緒完成
```

## 連線池設計策略

### 1. HTTP 連線池配置

每個執行緒使用獨立的 HTTP 連線池，避免執行緒間競爭：

```python
# 每個執行緒的 HTTP 連線池設定
HTTP_POOL_CONFIG = {
    'pool_connections': 20,        # 連線池大小
    'pool_maxsize': 20,           # 最大連線數
    'max_retries': 3,             # 重試次數
    'pool_block': True,           # 連線池滿時是否阻塞
    'timeout': (5, 30),           # 連線超時和讀取超時
}
```

### 2. 資料庫連線池配置

所有執行緒共享一個資料庫連線池，使用執行緒安全的實作：

```python
# 資料庫連線池設定
DATABASE_POOL_CONFIG = {
    'pool_size': 10,              # 基本連線數
    'max_overflow': 20,           # 額外連線數
    'pool_timeout': 30,           # 取得連線的超時時間
    'pool_recycle': 3600,         # 連線回收時間（秒）
    'pool_pre_ping': True,        # 使用前測試連線
}
```

## 詳細實作設計

### 1. 主要類別架構

```python
import asyncio
import aiohttp
import threading
from concurrent.futures import ThreadPoolExecutor
from sqlalchemy import create_engine
from sqlalchemy.pool import QueuePool
from queue import Queue
import time

class CrawlerManager:
    """爬蟲管理器 - 主控制類別"""
    
    def __init__(self, websites, num_threads=5):
        self.websites = websites
        self.num_threads = num_threads
        self.websites_per_thread = len(websites) // num_threads
        self.database_pool = self._create_database_pool()
        self.results_queue = Queue()
        
    def _create_database_pool(self):
        """創建資料庫連線池"""
        return create_engine(
            "mysql+pymysql://user:password@localhost/crawler_db",
            poolclass=QueuePool,
            pool_size=10,
            max_overflow=20,
            pool_timeout=30,
            pool_recycle=3600,
            pool_pre_ping=True,
            echo=False
        )
    
    def start_crawling(self):
        """啟動所有爬蟲執行緒"""
        threads = []
        
        for i in range(self.num_threads):
            start_idx = i * self.websites_per_thread
            end_idx = start_idx + self.websites_per_thread
            thread_websites = self.websites[start_idx:end_idx]
            
            crawler = ThreadCrawler(
                thread_id=i+1,
                websites=thread_websites,
                database_pool=self.database_pool,
                results_queue=self.results_queue
            )
            
            thread = threading.Thread(
                target=crawler.run,
                daemon=True,
                name=f"Crawler-Thread-{i+1}"
            )
            threads.append(thread)
            thread.start()
        
        return threads

class ThreadCrawler:
    """單一執行緒爬蟲"""
    
    def __init__(self, thread_id, websites, database_pool, results_queue):
        self.thread_id = thread_id
        self.websites = websites
        self.database_pool = database_pool
        self.results_queue = results_queue
        self.batch_size = 10
        self.batch_buffer = []
        
    def _create_http_session(self):
        """為此執行緒創建 HTTP 會話"""
        return aiohttp.ClientSession(
            connector=aiohttp.TCPConnector(
                limit=20,                    # 連線池大小
                limit_per_host=10,          # 每主機連線數
                ttl_dns_cache=300,          # DNS 快取時間
                use_dns_cache=True,
                keepalive_timeout=30,       # Keep-alive 超時
                enable_cleanup_closed=True
            ),
            timeout=aiohttp.ClientTimeout(
                total=30,
                connect=5
            )
        )
    
    async def crawl_website(self, session, url):
        """爬取單一網站"""
        try:
            start_time = time.time()
            async with session.get(url) as response:
                content = await response.text()
                end_time = time.time()
                
                return {
                    'url': url,
                    'status_code': response.status,
                    'content_length': len(content),
                    'response_time': end_time - start_time,
                    'thread_id': self.thread_id,
                    'timestamp': time.time(),
                    'success': True
                }
        except Exception as e:
            return {
                'url': url,
                'status_code': None,
                'content_length': 0,
                'response_time': None,
                'thread_id': self.thread_id,
                'timestamp': time.time(),
                'success': False,
                'error': str(e)
            }
    
    def save_batch_to_database(self, batch_data):
        """批次儲存資料到資料庫"""
        try:
            with self.database_pool.connect() as conn:
                # 使用批次插入提高效能
                insert_sql = """
                INSERT INTO crawl_results 
                (url, status_code, content_length, response_time, 
                 thread_id, timestamp, success, error)
                VALUES (%(url)s, %(status_code)s, %(content_length)s, 
                        %(response_time)s, %(thread_id)s, %(timestamp)s, 
                        %(success)s, %(error)s)
                """
                conn.execute(insert_sql, batch_data)
                conn.commit()
                
                print(f"執行緒 {self.thread_id}: 成功儲存 {len(batch_data)} 筆資料")
                
        except Exception as e:
            print(f"執行緒 {self.thread_id}: 資料庫儲存錯誤: {e}")
    
    async def run_async(self):
        """執行緒的非同步主要邏輯"""
        async with self._create_http_session() as session:
            for i, website in enumerate(self.websites, 1):
                # 爬取網站
                result = await self.crawl_website(session, website)
                self.batch_buffer.append(result)
                
                # 每10個網站或最後一批進行資料庫更新
                if len(self.batch_buffer) >= self.batch_size or i == len(self.websites):
                    self.save_batch_to_database(self.batch_buffer.copy())
                    self.batch_buffer.clear()
                
                # 添加小延遲避免過於頻繁的請求
                await asyncio.sleep(0.1)
                
                # 進度回報
                if i % 100 == 0:
                    print(f"執行緒 {self.thread_id}: 已完成 {i}/{len(self.websites)} 個網站")
    
    def run(self):
        """執行緒入口點"""
        print(f"執行緒 {self.thread_id}: 開始爬取 {len(self.websites)} 個網站")
        
        # 在新的事件迴圈中執行非同步程式碼
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            loop.run_until_complete(self.run_async())
        finally:
            loop.close()
            
        print(f"執行緒 {self.thread_id}: 爬取任務完成")
```

### 2. 資料庫表格設計

```sql
-- 爬蟲結果表
CREATE TABLE crawl_results (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    url VARCHAR(2048) NOT NULL,
    status_code INT,
    content_length INT DEFAULT 0,
    response_time DECIMAL(10,3),
    thread_id INT NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    success BOOLEAN DEFAULT FALSE,
    error TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    INDEX idx_thread_id (thread_id),
    INDEX idx_timestamp (timestamp),
    INDEX idx_success (success),
    INDEX idx_url_hash (url(255))
);

-- 爬蟲統計表
CREATE TABLE crawl_statistics (
    id INT PRIMARY KEY AUTO_INCREMENT,
    thread_id INT NOT NULL,
    total_websites INT DEFAULT 0,
    successful_crawls INT DEFAULT 0,
    failed_crawls INT DEFAULT 0,
    average_response_time DECIMAL(10,3),
    start_time TIMESTAMP,
    end_time TIMESTAMP,
    duration_seconds INT,
    
    UNIQUE KEY uk_thread_id (thread_id)
);
```

### 3. 主程式執行示例

```python
def main():
    # 載入網站清單
    websites = load_websites_from_file("websites_10000.txt")  # 10,000個網站
    
    # 創建爬蟲管理器
    crawler_manager = CrawlerManager(websites, num_threads=5)
    
    # 啟動爬蟲
    print("開始啟動多執行緒爬蟲...")
    threads = crawler_manager.start_crawling()
    
    # 等待所有執行緒完成
    for thread in threads:
        thread.join()
    
    print("所有爬蟲執行緒已完成")

def load_websites_from_file(filename):
    """從檔案載入網站清單"""
    with open(filename, 'r', encoding='utf-8') as f:
        return [line.strip() for line in f if line.strip()]

if __name__ == "__main__":
    main()
```

## 效能優化建議

### 1. 連線池調優

- **HTTP 連線池**: 每執行緒 20 個連線，避免過多連線導致資源浪費
- **資料庫連線池**: 共享池 10+20 個連線，支援 5 個執行緒並發存取
- **DNS 快取**: 啟用 DNS 快取減少查詢時間

### 2. 批次處理優化

- **批次大小**: 10 個網站一批，平衡記憶體使用和資料庫效能
- **非同步處理**: 使用 asyncio 提高單執行緒內的並發能力
- **錯誤處理**: 完善的異常處理避免執行緒崩潰

### 3. 監控與日誌

```python
import logging
from datetime import datetime

# 設定日誌系統
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(threadName)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f'crawler_{datetime.now().strftime("%Y%m%d")}.log'),
        logging.StreamHandler()
    ]
)

class CrawlerMonitor:
    """爬蟲監控器"""
    
    def __init__(self):
        self.start_time = time.time()
        self.thread_stats = {}
    
    def update_thread_progress(self, thread_id, completed, total):
        """更新執行緒進度"""
        self.thread_stats[thread_id] = {
            'completed': completed,
            'total': total,
            'progress': (completed / total) * 100
        }
    
    def get_overall_progress(self):
        """取得整體進度"""
        total_completed = sum(stats['completed'] for stats in self.thread_stats.values())
        total_websites = sum(stats['total'] for stats in self.thread_stats.values())
        
        if total_websites == 0:
            return 0
        
        return (total_completed / total_websites) * 100
    
    def print_status(self):
        """列印狀態資訊"""
        overall_progress = self.get_overall_progress()
        elapsed_time = time.time() - self.start_time
        
        print(f"\n=== 爬蟲狀態報告 ===")
        print(f"整體進度: {overall_progress:.2f}%")
        print(f"執行時間: {elapsed_time:.2f} 秒")
        
        for thread_id, stats in self.thread_stats.items():
            print(f"執行緒 {thread_id}: {stats['completed']}/{stats['total']} ({stats['progress']:.2f}%)")
```

## 部署與執行

### 1. 環境需求

```bash
# 安裝必要套件
pip install aiohttp sqlalchemy pymysql asyncio threading
```

### 2. 配置檔案

```python
# config.py
DATABASE_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'user': 'crawler_user',
    'password': 'your_password',
    'database': 'crawler_db',
    'charset': 'utf8mb4'
}

CRAWLER_CONFIG = {
    'num_threads': 5,
    'websites_per_thread': 2000,
    'batch_size': 10,
    'request_delay': 0.1,
    'max_retries': 3,
    'timeout': 30
}
```

### 3. 執行命令

```bash
# 啟動爬蟲
python crawler_main.py

# 背景執行
nohup python crawler_main.py > crawler.log 2>&1 &

# 監控進度
tail -f crawler.log
```

## 總結

此架構設計具有以下優勢：

1. **高效並發**: 5 個執行緒並行處理，每個執行緒內部使用 asyncio 進一步提升並發能力
2. **資源管理**: 合理的連線池配置避免資源浪費和競爭
3. **批次處理**: 每 10 個網站批次更新資料庫，平衡效能和即時性
4. **錯誤處理**: 完善的異常處理機制確保系統穩定性
5. **可監控性**: 詳細的日誌和進度監控
6. **可擴展性**: 易於調整執行緒數量和批次大小

這個設計能夠高效穩定地處理 10,000 個網站的爬取任務，同時保持良好的系統資源利用率。