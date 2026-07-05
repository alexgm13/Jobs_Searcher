import requests 
import json


url = "https://jsearch.p.rapidapi.com/search-v2"
payload = {
    "query" : "analista de datos en lima",
    "country" : "pe",
    "date_posted" : "month"
}
headers = {
    "x-rapidapi-key": "365ee901aemsh72c67dcec1f29a3p1d9b6ajsnd60fa40aa27c",
	"x-rapidapi-host": "jsearch.p.rapidapi.com",
	"Content-Type": "application/json"
}
response = requests.get(url=url, params= payload, headers= headers)

with open("respuesta.json", mode="a", encoding="utf-8") as file:
    json.dump(response.json(), file, indent=4)

print(response.url)
print(response.headers)




