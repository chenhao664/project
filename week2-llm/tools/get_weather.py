def get_weather(city):
    weather_data = {
        "北京": "晴天，12℃",
        "上海": "多云，18℃",
        "深圳": "小雨，24℃"
    }

    return weather_data.get(
        city,
        "暂时没有该城市的天气数据"
    )