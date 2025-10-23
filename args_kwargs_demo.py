#!/usr/bin/env python3
# -*- coding: utf-8 -*-

def scrapy_like_init_demo(city=None, *args, **kwargs):
    """模擬 Scrapy 爬蟲的 __init__ 方法"""
    
    print(f"\n=== Scrapy 式初始化示範 ===")
    print(f" {city}")
    print(f" {args}")
    print(f" {kwargs}")
    
    # 在實際 Scrapy 中，這裡會呼叫父類別的 __init__
    # super().__init__(*args, **kwargs)
    print("(在真實 Scrapy 中會呼叫 super().__init__(*args, **kwargs))")
# 測試 --Scrapy 式用法
scrapy_like_init_demo()
scrapy_like_init_demo("taipei")
scrapy_like_init_demo(None, "arg1", list=['arg2', 'arg3'])
scrapy_like_init_demo("tokyo", "extra_arg", debug=True, timeout=30)