
import csv
import json
import re
from pathlib import Path
from collections import defaultdict, Counter

# =========================
# 基本設定
# =========================

DATA_FOLDER = Path("trafficData")

OUTPUT_FILES = {
    "A1": "A1.json",
    "A2": "A2.json",
    "A1_A2": "A1_A2.json"
}

MONTHS = [str(i) for i in range(1, 13)]

# 台灣 22 個縣市
CITIES = [
    "臺北市", "新北市", "桃園市", "臺中市", "臺南市",
    "高雄市", "基隆市", "新竹市", "嘉義市",
    "新竹縣", "苗栗縣", "彰化縣", "南投縣", "雲林縣",
    "嘉義縣", "屏東縣", "宜蘭縣", "花蓮縣", "臺東縣",
    "澎湖縣", "金門縣", "連江縣"
]

# =========================
# 讀取 CSV
# =========================

def read_csv_file(file_path):
    """嘗試不同編碼讀取 CSV"""

    for encoding in ["utf-8-sig", "cp950", "big5"]:
        try:
            with open(file_path, "r", encoding=encoding, newline="") as f:
                sample = f.read(4096)
                f.seek(0)

                try:
                    dialect = csv.Sniffer().sniff(sample)
                except csv.Error:
                    dialect = csv.excel

                reader = csv.DictReader(f, dialect=dialect)

                rows = []
                for row in reader:
                    # 清除欄位名稱及內容的空白
                    cleaned = {
                        str(k).strip(): (v.strip() if v else "")
                        for k, v in row.items()
                        if k is not None
                    }
                    rows.append(cleaned)

                return rows

        except UnicodeDecodeError:
            continue

    print(f"無法讀取檔案：{file_path}")
    return []


# =========================
# 取得縣市及鄉鎮
# =========================

def get_town(address):
    if not address:
        return None

    address = address.strip().replace("台", "臺")

    city_name = None

    # 先判斷縣市
    for city in CITIES:
        if address.startswith(city):
            city_name = city
            address = address[len(city):]
            break

    if not city_name:
        return None

    # 再取得鄉鎮市區
    match = re.match(r"^(.+?(?:區|鄉|鎮|市))", address)

    if not match:
        return None

    town_name = match.group(1)

    return f"{city_name}-{town_name}"


# =========================
# 天候分類
# =========================

def get_weather(weather_name):
    weather_name = weather_name.strip()

    if "晴" in weather_name:
        return "sunny"

    if any(word in weather_name for word in ["雨", "雷"]):
        return "rainy"

    if any(word in weather_name for word in ["陰", "雲", "霧"]):
        return "cloudy"

    return None


# =========================
# 月份整理
# =========================

def get_month(value):
    match = re.search(r"\d+", value)

    if not match:
        return None

    month = int(match.group())

    if 1 <= month <= 12:
        return str(month)

    return None


# =========================
# 統計資料
# =========================

def create_empty_data():
    return defaultdict(
        lambda: {
            "sunny_monthly": Counter(),
            "rainy_monthly": Counter(),
            "cloudy_monthly": Counter()
        }
    )


def add_record(data, town, weather, month):
    key = f"{weather}_monthly"
    data[town][key][month] += 1


# =========================
# 轉換成 JSON 格式
# =========================

def export_json(data, output_file):
    result = []

    for town in sorted(data.keys()):
        record = {"town": town}

        for weather in ["sunny", "rainy", "cloudy"]:
            key = f"{weather}_monthly"

            # 確保每個月份都有資料，沒有資料就是 0
            record[key] = {
                month: data[town][key].get(month, 0)
                for month in MONTHS
            }

        result.append(record)

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print(f"完成輸出：{output_file}（{len(result)} 個鄉鎮）")


# =========================
# 主程式
# =========================

def main():
    if not DATA_FOLDER.exists():
        print("找不到 trafficData 資料夾！")
        return

    csv_files = list(DATA_FOLDER.glob("*.csv"))

    if not csv_files:
        print("trafficData 資料夾內沒有 CSV 檔案！")
        return

    print(f"找到 {len(csv_files)} 個 CSV 檔案")

    data_A1 = create_empty_data()
    data_A2 = create_empty_data()

    unknown_weather = Counter()
    unknown_address = Counter()
    total_rows = 0

    for file_path in csv_files:
        print(f"讀取：{file_path.name}")

        rows = read_csv_file(file_path)

        for row in rows:
            total_rows += 1

            category = row.get("事故類別名稱", "").strip().upper()
            address = row.get("發生地點", "")
            month = get_month(row.get("發生月份", ""))
            weather_name = row.get("天候名稱", "")

            # 只處理 A1、A2
            if category.startswith("A1"):
                target = data_A1
            elif category.startswith("A2"):
                target = data_A2
            else:
                continue

            town = get_town(address)
            if not town:
                unknown_address[address] += 1
                continue

            if not month:
                continue

            weather = get_weather(weather_name)
            if not weather:
                unknown_weather[weather_name] += 1
                continue

            add_record(target, town, weather, month)

    # 合併 A1 + A2
    combined = create_empty_data()

    for source in [data_A1, data_A2]:
        for town, weather_data in source.items():
            for weather in ["sunny", "rainy", "cloudy"]:
                key = f"{weather}_monthly"

                for month, count in weather_data[key].items():
                    combined[town][key][month] += count

    # 輸出三份 JSON
    export_json(data_A1, OUTPUT_FILES["A1"])
    export_json(data_A2, OUTPUT_FILES["A2"])
    export_json(combined, OUTPUT_FILES["A1_A2"])

    print("\n========== 處理完成 ==========")
    print(f"讀取資料筆數：{total_rows}")

    if unknown_weather:
        print("\n未分類的天候名稱：")
        for name, count in unknown_weather.items():
            print(f"  {name}: {count} 筆")

    if unknown_address:
        print("\n無法辨識的地點（前 20 種）：")
        for address, count in unknown_address.most_common(20):
            print(f"  {address}: {count} 筆")


if __name__ == "__main__":
    main()
