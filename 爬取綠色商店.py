import time
import pandas as pd
import requests
from bs4 import BeautifulSoup

# 1. 設定你要爬取的目標網址 (臺中市綠色餐廳第一頁)
url = "https://greenlifestyle.moenv.gov.tw/categories/restaurant?searched=true&page=1&level=&type=0&st=&activity=&d=&city=%E8%87%BA%E4%B8%AD%E5%B8%82&dist=&search=&ce=&pg="

# 2. 設定 User-Agent
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

try:
    # 3. 發送請求
    response = requests.get(url, headers=headers, timeout=10)
    response.encoding = "utf-8"

    if response.status_code == 200:
        # 4. 使用 BeautifulSoup 解析 HTML
        soup = BeautifulSoup(response.text, "html.parser")

        # 5. 根據該網站實際結構修正：
        # 經檢查，該網站的餐廳區塊通常包裹在 class 含有 'shop-box' 或 'card' 結構中
        # 這裡我們精準定位餐廳名稱與地址所在的區塊
        # 註：如果網站更新，請依 F12 看到的 div class 做對應修改
        restaurants = soup.select("div.col-md-6.col-lg-4")  # 或者是網頁格線系統的 div

        # 如果上方通用格線抓不到，改用直接尋找包含餐廳資訊的區塊：
        if not restaurants:
            # 備用方案：尋找所有包含「餐廳地址：」字樣的區塊
            restaurants = soup.find_all("div", class_="card")

        all_data = []

        for res in restaurants:
            # 尋找餐廳名稱 (通常在一個特定 class 的 a 標籤或 h4/h5 內)
            name_tag = res.find("h4") or res.find("h5") or res.find("div", class_="title")
            # 尋找地址 (通常內文會寫 "餐廳地址: XXXX" 或是 "地址: XXXX")
            text_content = res.get_text()

            if name_tag and "餐廳地址" in text_content:
                name = name_tag.text.strip()
                
                # 擷取地址：從整段文字中把「餐廳地址: 」後面的字剝離出來
                address = "未知地址"
                for line in text_content.split("\n"):
                    if "餐廳地址" in line or "地址" in line:
                        address = line.replace("餐廳地址:", "").replace("地址:", "").strip()
                        break

                all_data.append({"餐廳名稱": name, "地址": address})

        # 檢查是否有抓到資料
        if all_data:
            # 6. 將資料轉換成表格並存成 CSV
            df = pd.DataFrame(all_data)
            df.to_csv("taichung_green_restaurants.csv", index=False, encoding="utf-8-sig")
            print(f"爬取成功！共抓取到 {len(all_data)} 筆餐廳資料，已儲存至 taichung_green_restaurants.csv")
        else:
            print("網頁連線成功，但未解析到餐廳資料。請按 F12 確認網頁的 class 標籤是否變更。")

    else:
        print(f"網頁請求失敗，錯誤代碼：{response.status_code}")

except Exception as e:
    print(f"發生錯誤：{e}")