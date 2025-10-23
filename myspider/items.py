# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

import scrapy


class MyspiderItem(scrapy.Item):
    # define the fields for your item here like:
    # name = scrapy.Field()
    pass


class QuoteItem(scrapy.Item):
    """名言項目定義"""
    text = scrapy.Field()  # 名言內容
    author = scrapy.Field()  # 作者
    tags = scrapy.Field()  # 標籤列表
