import requests
import os
from pprint import pprint
import math

def get_location(user_city):
    location={}
    url_1="https://geocoding-api.open-meteo.com/v1/search"
    params_1={
    "name":f"{user_city}",
    "count": 1,
    "language": "en",
    "format": "json"
    }
    response=requests.get(url=url_1, params=params_1, timeout=5)
    if response.status_code==200:
        conv_resp=response.json()
        if conv_resp.get("results"):
            lat=conv_resp.get("results")[0].get("latitude")
            lon=conv_resp.get("results")[0].get("longitude")
            location["lat"]=lat
            location["lon"]=lon
    return location

def weather_info(location):
    lat=location["lat"]
    lon=location["lon"]
    url_2="https://api.open-meteo.com/v1/forecast?"
    params_2={
        "latitude":f"{lat}",
        "longitude":f"{lon}",
        "daily":"temperature_2m_max,precipitation_sum,et0_fao_evapotranspiration",
        "timezone": "auto"
        }

    response_2=requests.get(url=url_2, params=params_2, timeout=5)
    if response_2.status_code != 200:
        print(f"Weather API Error: {response_2.status_code}")
        return None
    if response_2.status_code==200:
        conv_resp_2=response_2.json()
        forecast_info=conv_resp_2.get("daily")
        time_date=forecast_info.get("time")
        temp_celcius=forecast_info.get("temperature_2m_max")
        precipitation=forecast_info.get("precipitation_sum")
        evaporation=forecast_info.get("et0_fao_evapotranspiration")
        result_list=[]
        for i in range(7):
            result_list.append((time_date[i], temp_celcius[i], precipitation[i], evaporation[i]))
    return result_list

def ai_response(result_list, user_city, plant_type):
    url_3="https://openrouter.ai/api/v1/chat/completions"
    api_key = os.getenv("OPENROUTER_API_KEY")
    if not api_key:
        raise ValueError("OPENROUTER_API_KEY is not set")
    headers= {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    payload= {
            "model": "xiaomi/mimo-v2-flash:free",
        "messages": [{"role": "user", "content": f"Here is 7-day weather pattern (date, temperature, precipitation, evaporation, respectively)in {user_city}: {result_list}. Now could you please give me tips to do for my {plant_type}\
                            plantation to keep it growing and safe in this weather and think about this town's weather features as well(Seasons should be taken into account) shortly?"}]
    }
    response = requests.post(url=url_3, headers=headers, json=payload)
    if response.status_code == 200:
        result = response.json()
        ai_message = result['choices'][0]['message']['content']
        return f"Chatbot says: {ai_message}"
    return f"OpenRouter Status: {response.status_code}"
try:
    user_city=input("enter city: ")
    plant_type=input("please choose what plants you are planting?")
    print(f"\nGathering data for {user_city}...")
    location=get_location(user_city)
    if not location:
        print(f" Could not find city: {user_city}. Recheck your city")
    else:
        result_list=weather_info(location)
        print("Analyzing weather patterns and calculating water balance...")
        if result_list is not None:
            all_temp_list=[]
            full_precipitation=0
            full_evap=0
            for tuple_item in result_list:
                each_temp=tuple_item[1]
                each_prec=tuple_item[2]
                each_evap=tuple_item[3]
                all_temp_list.append(each_temp)
                full_precipitation+=each_prec
                full_evap+=each_evap
            water_balance=full_precipitation-full_evap
            with open("the_final_report.txt", "w", encoding="utf-8") as file:
                for date, temp, prec, evap in result_list:
                    file.write(f"{date} | Temp: {temp} C | Rain: {prec}mm | Evap: {evap}mm\n")
                file.write("-" * 40+"\n")
                file.write(f"Average Temperature: {math.fsum(all_temp_list)/len(all_temp_list):.2f} C\n")
                file.write(f"Total Weekly Rain: {full_precipitation:.2f}mm\n")
                file.write(f"Total Evaporation: {full_evap:.2f}mm\n")
                file.write(f"Net Water Balance: {water_balance:.2f}mm\n")
                file.write("="*40+"\n")
                file.write("\nConsulting with AI Expert")
                print("Consulting with AI Gardening Expert...")
                ai_response_called=ai_response(result_list, user_city, plant_type)
                file.write(f"AI response: {ai_response_called}")
                print("\n" + "="*45)
                print(f" GARDENING REPORT for {user_city.upper()} ")
                print("="*45)
                for date, temp, prec, evap in result_list:
                    print(f"{date} | Temp: {temp}°C | Rain: {prec}mm | Evap: {evap}mm")
                
                print("-" * 45)
                print(f"Average Temp: {math.fsum(all_temp_list)/len(all_temp_list):.2f}°C")
                print(f"Water Balance: {water_balance:.2f}mm")
                print("-" * 45)
                print(f"\n{ai_response_called}") 
                print("\n" + "="*45)
                print("Successfully saved to 'the_final_report.txt'")
except requests.exceptions.ConnectionError:
    print("Error: No internet connection. Please check your network.")
except Exception as e:
    print(f"An unexpected error occurred: {e}")


