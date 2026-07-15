import requests

token =
response = requests.get(
    "https://api.vk.com/method/users.get",
    params={
        "access_token": token,
        "v": "5.199"
    }
)

print(response.json())
