import urllib.request
url = "https://google.com"
print(urllib.request.urlopen(url).status)