import scrapy
import re
import os
import urllib.parse
from datetime import datetime
from scrapy_playwright.page import PageMethod


class ExampleSpider(scrapy.Spider):
    name = "example"
    allowed_domains = ["zh.wikipedia.org"]
    start_urls = ["https://zh.wikipedia.org/zh-tw/%E5%85%AB%E9%87%8D%E7%A5%9E%E5%AD%90"]
    
    def __init__(self, *args, **kwargs):
        super(ExampleSpider, self).__init__(*args, **kwargs)
        self.logger.info("開始爬取維基百科八重神子頁面")
        
        # 創建截圖目錄
        self.screenshot_dir = "screenshots"
        if not os.path.exists(self.screenshot_dir):
            os.makedirs(self.screenshot_dir)

    def start_requests(self):
        for url in self.start_urls:
            yield scrapy.Request(
                url=url,
                meta={
                    "playwright": True,
                    "playwright_page_methods": [
                        PageMethod("wait_for_load_state", "networkidle"),
                        PageMethod("screenshot", path=f"{self.screenshot_dir}/wikipedia_yae_miko_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png", full_page=True),
                    ],
                },
            )

    def parse(self, response):
        # 記錄截圖完成
        self.logger.info("網頁截圖已完成")
        
        # 提取整個 body 標籤內的內容
        body_content = response.css('body').get()
        
        # 提取 body 內所有文字（包含子元素的文字）
        all_body_text = response.css('body *::text').getall()
        all_body_text_clean = ' '.join([text.strip() for text in all_body_text if text.strip()])
        
        # 提取頁面基本資訊
        title = response.css('title::text').get()
        
        self.logger.info(f"成功爬取頁面: {title}")
        self.logger.info(f"Body HTML 長度: {len(body_content) if body_content else 0}")
        self.logger.info(f"Body 文字長度: {len(all_body_text_clean)}")
        
        # 生成截圖檔案名稱
        screenshot_filename = f"wikipedia_yae_miko_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
        screenshot_path = os.path.join(self.screenshot_dir, screenshot_filename)
        
        yield {
            'url': response.url,
            'title': title,
            'body_html': body_content,  # 完整的 body HTML 內容
            'body_text': all_body_text_clean,  # body 內的所有文字內容
            'html_length': len(body_content) if body_content else 0,
            'text_length': len(all_body_text_clean),
            'screenshot_file': screenshot_filename,
            'screenshot_path': screenshot_path,
            'timestamp': datetime.now().isoformat()
        }

