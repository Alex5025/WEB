import scrapy


class CityWeatherSpider(scrapy.Spider):
    name = "city_weather"
    allowed_domains = ["weather.com", "openweathermap.org"]
    
    # 城市代碼對應表
    CITY_CODES = {
        'taipei': 'taipei-tw',
        'taichung': 'taichung-tw',
        'kaohsiung': 'kaohsiung-tw',
        'tainan': 'tainan-tw',
        'tokyo': 'tokyo-jp',
        'osaka': 'osaka-jp',
        'seoul': 'seoul-kr',
        'shanghai': 'shanghai-cn',
        'beijing': 'beijing-cn'
    }
    
    def __init__(self, city=None, *args, **kwargs):
        super(CityWeatherSpider, self).__init__(*args, **kwargs)
        
        # 處理城市參數
        self.city = city.lower() if city else "taipei"
        
        # 檢查城市是否支援
        if self.city not in self.CITY_CODES:
            self.logger.warning(f"不支援的城市: {self.city}，改用預設城市: taipei")
            self.city = "taipei"
        
        # 動態設定起始 URL
        city_code = self.CITY_CODES[self.city]
        self.start_urls = [
            f"https://weather.com/weather/today/l/{city_code}",
            # 可以加入更多天氣資料來源
        ]
        
        self.logger.info(f"開始爬取 {self.city} 的天氣資料...")

    def parse(self, response):
        """解析天氣資料"""
        
        # 提取基本資訊
        city_data = {
            'city': self.city,
            'source_url': response.url,
            'crawl_time': response.headers.get('Date', b'').decode('utf-8'),
        }
        
        # 根據不同的資料來源使用不同的解析邏輯
        if 'weather.com' in response.url:
            city_data.update(self.parse_weather_com(response))
        elif 'openweathermap.org' in response.url:
            city_data.update(self.parse_openweather(response))
        
        yield city_data
        
        # 可以進一步爬取詳細預報頁面
        forecast_url = response.css('a[href*="forecast"]::attr(href)').get()
        if forecast_url:
            yield response.follow(forecast_url, self.parse_forecast)

    def parse_weather_com(self, response):
        """解析 weather.com 的資料"""
        return {
            'temperature': response.css('[data-testid="TemperatureValue"]::text').get(),
            'condition': response.css('[data-testid="WeatherConditionsPhrase"]::text').get(),
            'humidity': response.css('[data-testid="HumiditySection"] span::text').get(),
            'wind': response.css('[data-testid="Wind"] span::text').get(),
        }
    
    def parse_openweather(self, response):
        """解析 OpenWeatherMap 的資料"""
        return {
            'temperature': response.css('.temp::text').get(),
            'condition': response.css('.weather-condition::text').get(),
            'humidity': response.css('.humidity::text').get(),
        }
    
    def parse_forecast(self, response):
        """解析未來天氣預報"""
        self.logger.info(f"解析 {self.city} 的天氣預報資料...")
        
        # 提取多日預報
        forecasts = []
        for day in response.css('.forecast-day'):
            forecast = {
                'city': self.city,
                'date': day.css('.date::text').get(),
                'high_temp': day.css('.high-temp::text').get(),
                'low_temp': day.css('.low-temp::text').get(),
                'condition': day.css('.condition::text').get(),
            }
            forecasts.append(forecast)
        
        yield {
            'city': self.city,
            'forecast_data': forecasts,
            'forecast_url': response.url
        }