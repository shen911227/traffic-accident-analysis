
import csv
from pathlib import Path
import json

# ==========================================
# 1. 設定檔案路徑
# ==========================================

BASE_DIR = Path(__file__).parent

CSV_FILE = BASE_DIR / "data" / "114年度直轄市及縣(市)總預算彙編(excel) - 政事別-經資.csv"
POPULATION_FILE = BASE_DIR / "data" / "鄉鎮戶數及人口數-114年1月.csv"

# ==========================================
# 2. 22 個縣市
# ==========================================

cities = [
    "臺北市", "新北市", "桃園市", "臺中市",
    "臺南市", "高雄市",
    "宜蘭縣", "新竹縣", "苗栗縣", "彰化縣",
    "南投縣", "雲林縣", "嘉義縣", "屏東縣",
    "臺東縣", "花蓮縣", "澎湖縣", "基隆市",
    "新竹市", "嘉義市", "金門縣", "連江縣"
]


# ==========================================
# 3. 數字轉換
# ==========================================

def parse_amount(value):

    value = value.strip().replace(",", "")

    if value in ["", "-"]:
        return 0

    return int(value)


# ==========================================
# 4. 建立資料結構
# ==========================================

result = {}

for city in cities:
    result[city] = {
        "警政支出": 0,
        "經濟發展支出": 0,
        "交通支出": 0,
        "環境保護支出": 0,
        "人口數": 0
    }


# ==========================================
# 5. 讀取 CSV
# ==========================================

for encoding in ["utf-8-sig", "cp950", "big5"]:

    try:
        with open(CSV_FILE, "r", encoding=encoding, newline="") as file:
            rows = list(csv.reader(file))

        print(f"成功讀取 CSV，編碼：{encoding}")
        break

    except UnicodeDecodeError:
        continue

else:
    raise ValueError("無法辨識 CSV 編碼")


print("CSV 實際讀取路徑：", CSV_FILE.resolve())
print("經資門標記：", rows[6][0])
print("新北市警政支出：", rows[9][6])


# ==========================================
# 6. 擷取四個區塊的資料
# ==========================================

seen_police = set()
seen_economy = set()
seen_environment = set()

for row in rows:

    if len(row) < 27:
        continue

    # 第一個區塊：警政支出
    city = row[0].strip()

    if city in result and city not in seen_police:
        result[city]["警政支出"] = parse_amount(row[6])
        seen_police.add(city)

    # 第二個區塊：經濟發展、交通支出
    city = row[10].strip()

    if city in result and city not in seen_economy:
        result[city]["經濟發展支出"] = parse_amount(row[13])
        result[city]["交通支出"] = parse_amount(row[16])
        seen_economy.add(city)

    # 第三個區塊：環境保護支出
    city = row[20].strip()

    if city in result and city not in seen_environment:
        result[city]["環境保護支出"] = parse_amount(row[26])
        seen_environment.add(city)


# ==========================================
# 7. 讀取各縣市人口數
# ==========================================

population_data = {}

with open(POPULATION_FILE, "r", encoding="utf-8-sig", newline="") as f:

    reader = csv.reader(f)

    for row in reader:

        if len(row) < 3:
            continue

        city = row[0].strip()

        # 清除空白
        city = city.replace(" ", "").replace("\u3000", "").replace("\xa0", "")

        # 只保留縣市
        if not city.endswith(("市", "縣")):
            continue

        if city == "總計":
            continue

        population = row[2].replace(",", "").strip()

        if population.isdigit():
            population_data[city] = int(population)


# 將人口數放入原本的 result
for city in cities:

    if city in population_data:
        result[city]["人口數"] = population_data[city]

    else:
        print(f"⚠️ 找不到 {city} 的人口資料")


# ==========================================
# 7. 輸出結果
# ==========================================

print("\n========== 114 年度各縣市預算 ==========")
print("單位：新臺幣元\n")

print(
    f"{'縣市':<8}"
    f"{'警政支出':>15}"
    f"{'經濟發展支出':>18}"
    f"{'交通支出':>15}"
    f"{'環境保護支出':>18}"
    f"{'人口數':>15}"
)

print("-" * 95)

for city in cities:

    data = result[city]

    print(
        f"{city:<8}"
        f"{data['警政支出']:>15,}"
        f"{data['經濟發展支出']:>18,}"
        f"{data['交通支出']:>15,}"
        f"{data['環境保護支出']:>18,}"
        f"{data['人口數']:>15,}"
    )

# ==========================================
# 8. 檢查資料筆數
# ==========================================

print("\n成功整理縣市數量：", len(result))



# ==========================================
# 9. 輸出 JSON，供 Vue 使用
# ==========================================

# 確認 22 個縣市資料都有擷取成功
if not (
    len(seen_police) == 22
    and len(seen_economy) == 22
    and len(seen_environment) == 22
):
    raise ValueError("部分縣市資料尚未成功擷取，取消輸出 JSON")

if len(population_data) < 22 or any(
    result[city]["人口數"] == 0 for city in cities
):
    raise ValueError("部分縣市人口資料缺失，取消輸出 JSON")

# 千元轉換成元
json_data = {
    "年度": 114,
    "單位": {
        "預算": "元",
        "人口數": "人"
    },
    "資料": {}
}

for city in cities:
    json_data["資料"][city] = {
        key: value
        for key, value in result[city].items()
    }

# 輸出位置：src/dataProcess/data/budget114.json
OUTPUT_FILE = BASE_DIR / "data" / "budget114.json"

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
    json.dump(
        json_data,
        file,
        ensure_ascii=False,
        indent=2
    )

print("\nJSON 輸出成功：", OUTPUT_FILE)








# # ==========================================
# # 1. 設定檔案路徑
# # ==========================================



# BASE_DIR = Path(__file__).parent

# CSV_FILE = BASE_DIR / "data" / "鄉鎮戶數及人口數-114年1月.csv"

# OUTPUT_FILE = BASE_DIR / "city_population.json"

# # ==========================================
# # 2. 讀取 CSV
# # ==========================================
# population_data = {}

# with open(CSV_FILE, "r", encoding="utf-8-sig", newline="") as f:

#     reader = csv.reader(f)

#     for row in reader:

#         if len(row) < 3:
#             continue

#         city = row[0].strip()

#         # 清除全形空白、一般空白
#         city = city.replace(" ", "").replace("\u3000", "").replace("\xa0", "")

#         # 只保留縣市
#         if not city.endswith(("市", "縣")):
#             continue

#         # 排除鄉鎮區等資料
#         if city in ["總計"]:
#             continue

#         # 取得人口數（第 3 欄）
#         population = row[2].replace(",", "").strip()

#         if population.isdigit():
#             population_data[city] = int(population)

# # ==========================================
# # 3. 輸出 JSON
# # ==========================================
# with open(OUTPUT_FILE, "w", encoding="utf-8") as f:

#     json.dump(
#         population_data,
#         f,
#         ensure_ascii=False,
#         indent=2
#     )

# # ==========================================
# # 4. 顯示結果
# # ==========================================
# print("========== 各縣市人口總數 ==========")

# for city, population in population_data.items():
#     print(f"{city}: {population:,}")

# print(f"\n取得縣市數量：{len(population_data)}")
# print(f"JSON 儲存位置：{OUTPUT_FILE}")