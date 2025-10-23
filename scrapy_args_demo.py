#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Scrapy 中 *args, **kwargs 的實際應用說明
"""

# 模擬 Scrapy 的基底類別
class BaseSpider:
    def __init__(self, name=None, start_urls=None, settings=None, crawler=None):
        self.name = name
        self.start_urls = start_urls or []
        self.settings = settings
        self.crawler = crawler
        print(f"BaseSpider 初始化完成: name={name}, start_urls={start_urls}")


# 不使用 *args, **kwargs 的問題示範
class ProblematicSpider(BaseSpider):
    def __init__(self, city=None):
        # 這樣會有問題！無法傳遞其他參數給父類別
        super().__init__()  # 父類別的參數都丟失了
        self.city = city


# 正確的做法：使用 *args, **kwargs
class CorrectSpider(BaseSpider):
    def __init__(self, city=None, *args, **kwargs):
        # 將所有其他參數傳遞給父類別
        super().__init__(*args, **kwargs)
        self.city = city


if __name__ == "__main__":
    print("=== Scrapy 中 *args, **kwargs 的重要性 ===\n")
    
    # 模擬 Scrapy 如何呼叫爬蟲
    scrapy_internal_params = {
        'name': 'weather_spider',
        'start_urls': ['https://weather.com'],
        'settings': {'USER_AGENT': 'MyBot'},
        'crawler': 'CrawlerInstance'
    }
    
    print("1. 問題做法（參數丟失）:")
    try:
        spider1 = ProblematicSpider(
            city="taipei",
            **scrapy_internal_params  # 這些參數無法傳遞給父類別
        )
    except TypeError as e:
        print(f"錯誤: {e}")
    
    print("\n2. 正確做法（參數正確傳遞）:")
    spider2 = CorrectSpider(
        city="taipei",
        **scrapy_internal_params
    )
    print(f"城市: {spider2.city}")
    print(f"爬蟲名稱: {spider2.name}")
    print(f"起始 URLs: {spider2.start_urls}")
    
    print("\n3. 實際 Scrapy 命令列對應:")
    print("scrapy crawl city_weather -a city=taipei")
    print("↓")
    print("CityWeatherSpider(city='taipei', name='city_weather', ...)")