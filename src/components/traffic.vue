
<template>
  <div class="topo-map-dashboard">
    <h2>
      114年 多縣市鄉鎮級
      {{ store.accidentType.replace('_', ' + ') }}
      交通事故分布圖
    </h2>

    <div class="map-controls">
      <button @click="clearSelection">
        清除選取
      </button>
    </div>

    <div class="map-container">
      <svg ref="svgRef" width="700" height="700"></svg>
    </div>
  </div>

  <div class="weather-selector">
    <button
      v-for="weather in ['全部', '晴天', '雨天', '陰天']"
      :key="weather"
      :class="[
        'weather-btn',
        `weather-${weather}`,
        { active: selectedWeather === weather }
      ]"
      @click="selectedWeather = weather"
    >
      {{ weather }}
    </button>
  </div>
</template>

<script setup>
import { storeToRefs } from 'pinia'
import { useTrafficStore } from '../stores/trafficStore'
import { ref, computed, onMounted, watch } from 'vue'
import * as d3 from 'd3'
import * as topojson from 'topojson-client'

const svgRef = ref(null)

const store = useTrafficStore()
const selectedCities = computed(() => store.selectedCities)

const { selectedWeather } = storeToRefs(store)

// 清除目前選取的縣市及鄉鎮
function clearSelection() {
  store.setCity('全部', null)
}

function getCityOpacity(cityName) {

  // 多縣市刷選模式
  if (selectedCities.value.length > 0) {
    return selectedCities.value.includes(cityName)
      ? 1
      : 0.15
  }

  // 原本單一縣市選取模式
  if (store.selectedCity !== '全部') {
    return store.selectedCity === cityName
      ? 1
      : 0.15
  }

  // 預設全部顯示
  return 1
}

onMounted(async () => {
  try {
    await store.loadData()

    const loadJson = async (url) => {
      const res = await fetch(url)

      if (!res.ok) {
        throw new Error(`找不到檔案: ${url} (HTTP ${res.status})`)
      }

      const contentType = res.headers.get('content-type')

      if (!contentType?.includes('application/json')) {
        const text = await res.text()

        throw new Error(
          `載入的不是 JSON！\n` +
          `網址：${url}\n` +
          `Content-Type：${contentType}\n` +
          `回傳內容：${text.slice(0, 100)}`
        )
      }

      return await res.json()
    }

    console.log('1. 開始載入全國 22 個縣市 TopoJSON 地圖檔案...')

    // 1. 定義所有 22 個縣市的 TopoJSON 檔案
    const fileList = [
      '/taiwan-towns-09007.topo.json',
      '/taiwan-towns-09020.topo.json',
      '/taiwan-towns-10002.topo.json',
      '/taiwan-towns-10004.topo.json',
      '/taiwan-towns-10005.topo.json',
      '/taiwan-towns-10007.topo.json',
      '/taiwan-towns-10008.topo.json',
      '/taiwan-towns-10009.topo.json',
      '/taiwan-towns-10010.topo.json',
      '/taiwan-towns-10013.topo.json',
      '/taiwan-towns-10014.topo.json',
      '/taiwan-towns-10015.topo.json',
      '/taiwan-towns-10016.topo.json',
      '/taiwan-towns-10017.topo.json',
      '/taiwan-towns-10018.topo.json',
      '/taiwan-towns-10020.topo.json',
      '/taiwan-towns-63000.topo.json',
      '/taiwan-towns-64000.topo.json',
      '/taiwan-towns-65000.topo.json',
      '/taiwan-towns-66000.topo.json',
      '/taiwan-towns-67000.topo.json',
      '/taiwan-towns-68000.topo.json'
    ]

    // 2. 平行載入所有 TopoJSON
    const topoResults = await Promise.all(
      fileList.map(url => loadJson(url))
    )

    console.log('2. 地圖檔案載入成功，開始轉換 GeoJSON...')


    // 使用 Pinia 目前選擇的事故資料
    console.log('目前事故類型：', store.accidentType)

    const trafficData = store.currentAccidentData

    console.log(`成功取得 ${trafficData.length} 個行政區事故資料`)



    // 3. 轉換為 GeoJSON Features
    let allFeatures = []

    topoResults.forEach((topoData) => {
      if (topoData && topoData.objects) {
        const objectKey = Object.keys(topoData.objects)[0]

        const features = topojson.feature(
          topoData,
          topoData.objects[objectKey]
        ).features

        allFeatures = allFeatures.concat(features)
      }
    })

    console.log(`成功載入全國共 ${allFeatures.length} 個行政區圖形`)
    console.log('第一個行政區資料：', allFeatures[0])
    console.log('行政區屬性：', allFeatures[0]?.properties)

    // 4. 建立模擬事故資料
    // Key 使用行政區代碼，避免不同縣市的同名鄉鎮發生衝突
    const cityNameMap = {
      '09007': '連江縣',
      '09020': '金門縣',
      '10002': '宜蘭縣',
      '10004': '新竹縣',
      '10005': '苗栗縣',
      '10007': '彰化縣',
      '10008': '南投縣',
      '10009': '雲林縣',
      '10010': '嘉義縣',
      '10013': '屏東縣',
      '10014': '臺東縣',
      '10015': '花蓮縣',
      '10016': '澎湖縣',
      '10017': '基隆市',
      '10018': '新竹市',
      '10020': '嘉義市',
      '63000': '臺北市',
      '64000': '高雄市',
      '65000': '新北市',
      '66000': '臺中市',
      '67000': '臺南市',
      '68000': '桃園市'
    }

    // 將 JSON 轉換成 Map，方便快速查詢
    let townMap = new Map()

    function rebuildTownMap() {

      // 取得目前選擇的事故資料
      const trafficData = store.currentAccidentData

      // 重新建立 Map
      townMap = new Map(
        trafficData.map(item => {

          // 計算全年晴天事故
          const sunny = Object.values(item.sunny_monthly)
            .reduce((sum, count) => sum + Number(count), 0)

          // 計算全年雨天事故
          const rainy = Object.values(item.rainy_monthly)
            .reduce((sum, count) => sum + Number(count), 0)

          // 計算全年陰天事故
          const cloudy = Object.values(item.cloudy_monthly)
            .reduce((sum, count) => sum + Number(count), 0)

          // 全年總事故
          const total = sunny + rainy + cloudy

          return [
            item.town,
            {
              sunny,
              rainy,
              cloudy,
              total
            }
          ]
        })
      )
    }

    console.log('事故資料 Map 建立完成')
    console.log('臺北市-大安區：', townMap.get('臺北市-大安區'))

    // 5. 設定各縣市代表色
    // 這裡的色彩是示範配色，可以自行調整
    const cityBaseColors = {
      '09007': '#2196F3',
      '09020': '#4CAF50',
      '10002': '#FF9800',
      '10004': '#9C27B0',
      '10005': '#E91E63',
      '10007': '#00BCD4',
      '10008': '#795548',
      '10009': '#607D8B',
      '10010': '#FFC107',
      '10013': '#8BC34A',
      '10014': '#673AB7',
      '10015': '#009688',
      '10016': '#F44336',
      '10017': '#3F51B5',
      '10018': '#CDDC39',
      '10020': '#FF5722',
      '63000': '#2196F3',
      '64000': '#4CAF50',
      '65000': '#FF9800',
      '66000': '#9C27B0',
      '67000': '#E91E63',
      '68000': '#00BCD4'
    }

    // 6. 計算各縣市內的事故數量最大值
    const cityMaxValues = new Map()

    allFeatures.forEach(d => {
      const cityCode = String(d.properties.id).substring(0, 5)
      // const count = townMap.get(String(d.properties.id))

      const count = getTownCount(d)

      if (count !== undefined) {
        const currentMax = cityMaxValues.get(cityCode) || 0
        cityMaxValues.set(cityCode, Math.max(currentMax, count))
      }
    })

    // 根據 GeoJSON 行政區資料取得事故數量
    function getTownCount(d) {
      const townId = String(d.properties.id)
      const cityCode = townId.substring(0, 5)

      const cityName = cityNameMap[cityCode]
      const townName = d.properties.name

      const key = `${cityName}-${townName}`

      const weatherData = townMap.get(key)

      if (!weatherData) return undefined

      // 依照選擇的天候回傳事故數
      switch (selectedWeather.value) {
        case '晴天':
          return weatherData.sunny

        case '雨天':
          return weatherData.rainy

        case '陰天':
          return weatherData.cloudy

        default:
          return weatherData.total
      }
    }


    // 計算全國最高事故數
    let globalMaxValue = 0

    console.log('全國最高事故數：', globalMaxValue)


    // 7. 依照縣市代表色及事故數量決定填色
    // 依照全國統一事故數量決定填色
    function getTownColor(cityCode, count) {
      const baseColor = cityBaseColors[cityCode] || '#888888'

      if (count === undefined) {
        return d3.interpolateRgb('#ffffff', baseColor)(0.15)
      }

      // 依照目前天候的最大事故數計算比例
      const intensity = globalMaxValue > 0
        ? Math.min(count / globalMaxValue, 1)
        : 0

      return d3.interpolateRgb('#ffffff', baseColor)(
        0.4 + intensity * 0.6
      )
    }

    // 8. 設定 SVG 與投影
    const width = 700
    const height = 700

    const svg = d3.select(svgRef.value)

    // 建立地圖群組，所有圖形都放在這裡
    const mapGroup = svg.append('g')
      .attr('class', 'map-group')

    const projection = d3.geoMercator()
      .center([121.0, 23.8])
      .scale(9000)
      .translate([width / 2, height / 2])

    const pathGenerator = d3.geoPath()
      .projection(projection)

    // 9. 繪製鄉鎮區域
    const townPaths = mapGroup.selectAll('.town-area')
      .data(allFeatures)
      .enter()
      .append('path')
      .attr('class', 'town-area')
      .attr('d', pathGenerator)
      .attr('fill', d => {
        const townId = String(d.properties.id)
        const cityCode = townId.substring(0, 5)
        const count = getTownCount(d)

        return getTownColor(cityCode, count)
      })
      .attr('opacity', d => {
        const cityCode = String(d.properties.id).substring(0, 5)
        const cityName = cityNameMap[cityCode]

        return getCityOpacity(cityName)
      })
      .attr('stroke', '#555555')
      .attr('stroke-width', 0.5)
      .on('click', (event, d) => {

        const townId = String(d.properties.id)
        const cityCode = townId.substring(0, 5)
        const cityName = cityNameMap[cityCode]
        const townName = d.properties.name

        // 按住 Ctrl（Mac 支援 Command）時
        if (event.ctrlKey || event.metaKey) {

          // 取得目前已選取的縣市
          let cities = [...store.selectedCities]

          // 如果目前是單一縣市模式，先保留原本選取的縣市
          if (
            cities.length === 0 &&
            store.selectedCity !== '全部'
          ) {
            cities.push(store.selectedCity)
          }

          // 判斷目前點擊的縣市是否已經選取
          if (cities.includes(cityName)) {

            // 已選取：取消選取
            cities = cities.filter(city => city !== cityName)

          } else {

            // 未選取：加入縣市
            cities.push(cityName)
          }

          // 更新 Pinia 多縣市狀態
          store.setCities(cities)

          console.log('目前多選縣市：', cities)

        } else {

          // 一般點擊：維持原本單一鄉鎮選取功能
          store.setTown(
            cityName,
            cityCode,
            townName,
            townId
          )

          console.log('選取縣市：', cityName)
          console.log('選取鄉鎮：', townName)
        }
      })
      .style('cursor', 'pointer')

    // 獨立建立 Tooltip，不要改變 townPaths 的指向
    townPaths.append('title')
      .text(d => {
        const count = getTownCount(d)
        const townName = d.properties.name

        return count !== undefined
          ? `${townName}\n114年 A2 受傷事故: ${count} 件`
          : `${townName}: 無模擬資料`
      })


    // 10. 繪製縣市外圍邊界
    topoResults.forEach((topoData) => {
      const objectKey = Object.keys(topoData.objects)[0]

      const mesh = topojson.mesh(
        topoData,
        topoData.objects[objectKey],
        (a, b) => a === b
      )

      mapGroup.append('path')
        .datum(mesh)
        .attr('class', 'city-boundary')
        .attr('d', pathGenerator)
        .attr('fill', 'none')
        .attr('stroke', '#ffffff')
        .attr('stroke-width', 1.5)
        .attr('stroke-linejoin', 'round')
        .attr('pointer-events', 'none')
    })



    // 監聽天候選擇，重新更新地圖
    // 監聽事故類型及天氣，重新更新地圖
    watch(
      [
        () => store.currentAccidentData,
        selectedWeather
      ],
      () => {

        // 1. 重新建立目前事故類型的鄉鎮資料
        rebuildTownMap()

        // 2. 重新計算全國最大事故數
        globalMaxValue = Math.max(
          ...allFeatures.map(d => getTownCount(d) ?? 0)
        )

        console.log('目前事故類型：', store.accidentType)
        console.log('目前天候：', selectedWeather.value)
        console.log('全國最高事故數：', globalMaxValue)

        // 3. 更新地圖顏色
        townPaths
          .attr('fill', d => {
            const cityCode = String(d.properties.id).substring(0, 5)
            const count = getTownCount(d)

            return getTownColor(cityCode, count)
          })

        // 4. 更新 Tooltip
        townPaths.select('title')
          .text(d => {

            const count = getTownCount(d)
            const townName = d.properties.name

            return count !== undefined
              ? `${townName}\n${store.accidentType} ${selectedWeather.value} 事故: ${count} 件`
              : `${townName}: 無資料`
          })

      },
      {
        immediate: true,
        deep: true
      }
    )


    // 12. 監聽其他視窗的選取狀態
    watch(
      () => [
        store.selectedCityCode,
        store.selectedTownId
      ],
      () => {

        townPaths
          .attr('stroke', d => {

            const townId = String(d.properties.id)
            const cityCode = townId.substring(0, 5)

            if (store.selectedTownId === townId) {
              return '#000000'
            }

            if (store.selectedCityCode === cityCode) {
              return '#333333'
            }

            return '#555555'
          })

          .attr('stroke-width', d => {

            const townId = String(d.properties.id)
            const cityCode = townId.substring(0, 5)

            if (store.selectedTownId === townId) {
              return 2.5
            }

            if (store.selectedCityCode === cityCode) {
              return 1.2
            }

            return 0.5
          })

      },
      { immediate: true }
    )

    // 監聽多縣市刷選及單一縣市選取狀態
    watch(
      [selectedCities, () => store.selectedCity],
      () => {
        townPaths
          .transition()
          .duration(300)
          .attr('opacity', d => {
            const cityCode = String(d.properties.id).substring(0, 5)
            const cityName = cityNameMap[cityCode]

            return getCityOpacity(cityName)
          })
      },
      { deep: true }
    )



    // 11. 設定 Zoom 放大縮小功能
    const zoom = d3.zoom()
      .scaleExtent([1, 8])
      .extent([[0, 0], [width, height]])
      .on('zoom', (event) => {
        mapGroup.attr('transform', event.transform)
      })

    svg.call(zoom)

    console.log('3. 地圖渲染完成！')



  } catch (error) {
    console.error('❌ 發生錯誤：', error)
    console.error('錯誤位置：', error.stack)
  }
})
</script>

<style scoped>
.topo-map-dashboard {
  display: flex;
  flex-direction: column;
  align-items: center;
  font-family: sans-serif;
  background-color: #121212;
  color: #e0e0e0;
  padding: 20px;
  border-radius: 12px;
}

.topo-map-dashboard h2 {
  font-size: 1.25rem;
  margin-bottom: 16px;
  letter-spacing: 1px;
}

.map-container {
  width: 700px;
  height: 700px;
  overflow: hidden;
  border-radius: 8px;
}

.map-container svg {
  display: block;
  width: 700px;
  height: 700px;
  background-color: #1e1e1e;
  border-radius: 8px;
  box-shadow: 0 8px 16px rgba(0, 0, 0, 0.5);
  cursor: grab;
  touch-action: none;
}

.map-container svg:active {
  cursor: grabbing;
}

.weather-selector {
  display: flex;
  justify-content: center;
  gap: 12px;
  margin-top: 16px;
}

.weather-btn {
  padding: 8px 22px;
  border: 1px solid #555;
  border-radius: 8px;
  background-color: #2a2a2a;
  color: #aaa;
  cursor: pointer;
  transition: all 0.2s ease;
}

/* 全部 */
.weather-全部.active {
  background-color: #64748b;
  color: white;
  border-color: #64748b;
}

/* 晴天 */
.weather-晴天.active {
  background-color: #e5a832;
  color: #121212;
  border-color: #e5a832;
}

/* 雨天 */
.weather-雨天.active {
  background-color: #3182ce;
  color: white;
  border-color: #3182ce;
}

/* 陰天 */
.weather-陰天.active {
  background-color: #7c8798;
  color: white;
  border-color: #7c8798;
}

/* 滑鼠移過效果 */
.weather-btn:hover {
  filter: brightness(1.2);
}


</style>
