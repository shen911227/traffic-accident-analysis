
// 讀取 JSON
async function fetchJSON(url) {
  const response = await fetch(url)
  const text = await response.text()

  console.log('資料讀取：', {
    url: response.url,
    status: response.status,
    contentType: response.headers.get('content-type'),
    preview: text.substring(0, 150)
  })

  if (!response.ok) {
    throw new Error(`HTTP ${response.status}：${url}`)
  }

  try {
    return JSON.parse(text)
  } catch (error) {
    throw new Error(`JSON 格式錯誤或取得 HTML：${url}`)
  }
}

// 載入三種事故資料
export async function loadAccidentData() {
  const [A1, A2, A1_A2] = await Promise.all([
    fetchJSON('/A1.json'),
    fetchJSON('/A2.json'),
    fetchJSON('/A1_A2.json')
  ])

  return { A1, A2, A1_A2 }
}

// 將鄉鎮事故資料加總成縣市事故資料

// 將鄉鎮事故資料加總成縣市事故資料
export function getCityAccidentData(
  source,
  selectedWeather = '全部',
  selectedMonths = [1, 12]
) {
  const result = {}

  const weatherMap = {
    '全部': [
      'sunny_monthly',
      'cloudy_monthly',
      'rainy_monthly'
    ],
    '晴天': ['sunny_monthly'],
    '陰天': ['cloudy_monthly'],
    '雨天': ['rainy_monthly']
  }

  // 根據目前選擇的天氣決定要加總哪些資料
  const weatherTypes =
    weatherMap[selectedWeather] || weatherMap['全部']

  const startMonth = Math.min(...selectedMonths)
  const endMonth = Math.max(...selectedMonths)

  source.forEach(item => {
    const city = item.town.split('-')[0]

    if (!result[city]) {
      result[city] = 0
    }

    // 使用外部選擇的天氣，不要重新宣告 weatherTypes
    weatherTypes.forEach(weather => {
      const monthly = item[weather] || {}

      for (let month = startMonth; month <= endMonth; month++) {
        result[city] += Number(monthly[String(month)]) || 0
      }
    })
  })

  return result
}

