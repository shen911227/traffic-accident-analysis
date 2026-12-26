<template>
  <div class="line-chart">
    <h3>
    {{ trafficStore.accidentType.replace('_', ' + ') }}
    每月交通事故趨勢
    </h3>

    <svg ref="svgRef"></svg>
    
    <!-- 座標軸說明 -->
    <div class="axis-description">
    <span>📅 X 軸：月份（1 月～12 月）</span>
    <span>📊 Y 軸：交通事故涉入人次（人次）</span>
    </div>

    <!-- 縣市顏色圖例 -->
    <div class="city-legend">
      <div
        v-for="city in legendCities"
        :key="city"
        class="legend-item"
      >
        <span
          class="legend-color"
          :style="{ backgroundColor: getCityColor(city) }"
        ></span>

        <span>{{ city }}</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import * as d3 from 'd3'
import { useTrafficStore } from '../stores/trafficStore'

const trafficStore = useTrafficStore()
const svgRef = ref(null)

let trafficData = []

// 1. 縣市代碼與名稱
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


// 2. 地圖使用的縣市代表色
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

// 將縣市名稱轉換成代碼
const cityCodeMap = Object.fromEntries(
    Object.entries(cityNameMap).map(([code, name]) => [name, code])
)

// 縣市圖例

// 依照目前篩選條件決定要顯示哪些縣市
const legendCities = computed(() => {

    // 多縣市刷選
    if (trafficStore.selectedCities.length > 0) {
        return trafficStore.selectedCities
    }

    // 單一縣市
    if (trafficStore.selectedCity !== '全部') {
        return [trafficStore.selectedCity]
    }

    // 全部縣市
    return Object.values(cityNameMap)
})

// 取得縣市代表色
function getCityColor(cityName) {
    const cityCode = cityCodeMap[cityName]

    return cityBaseColors[cityCode] || '#999999'
}

// 3. 取得某個月的事故數

function getMonthlyCount(item, month) {
    let monthlyData = []

    if (trafficStore.selectedWeather === '晴天') {
        monthlyData = item.sunny_monthly
    } else if (trafficStore.selectedWeather === '雨天') {
        monthlyData = item.rainy_monthly
    } else if (trafficStore.selectedWeather === '陰天') {
        monthlyData = item.cloudy_monthly
    } else {
        const sunny = item.sunny_monthly || {}
        const rainy = item.rainy_monthly || {}
        const cloudy = item.cloudy_monthly || {}

        return (
        Number(sunny[month] ?? 0) +
        Number(rainy[month] ?? 0) +
        Number(cloudy[month] ?? 0)
        )
    }

    return Number(monthlyData?.[month] ?? 0)
}

// 4. 統計縣市每月事故數

// filterCity = true：依照選取縣市篩選
// filterCity = false：統計全國
function getCityMonthlyData(filterCity = true) {
    const cityMap = new Map()

    const selectedCity = trafficStore.selectedCity
    const selectedCities = trafficStore.selectedCities

    trafficData.forEach(item => {

        // 取得鄉鎮所屬縣市
        const cityName = item.town.split('-')[0]

        // 縣市篩選
        if (filterCity) {

            // 優先處理多縣市刷選
            if (selectedCities.length > 0) {

                if (!selectedCities.includes(cityName)) {
                    return
                }

            } 
            // 原本單一縣市篩選
            else if (
                selectedCity !== '全部' &&
                cityName !== selectedCity
            ) {
                return
            }
        }

        if (!cityMap.has(cityName)) {
            cityMap.set(cityName, Array(12).fill(0))
        }

        const monthlyCounts = cityMap.get(cityName)

        for (let month = 1; month <= 12; month++) {
            monthlyCounts[month - 1] += getMonthlyCount(item, month)
        }
    })

    return Array.from(cityMap, ([name, values]) => ({
        name,
        values
    }))
}

// 5. 繪製折線圖
function drawChart() {
    if (!svgRef.value || trafficData.length === 0) return

    const data = getCityMonthlyData(true)
    const nationalData = getCityMonthlyData(false)

    console.log('開始重新繪製折線圖')
    console.log('目前天候：', trafficStore.selectedWeather)
    console.log('目前縣市：', trafficStore.selectedCity)
    console.log('折線圖資料：', data)
    console.table(
        data.map(city => ({
            縣市: city.name,
            '1月': city.values[0],
            '2月': city.values[1],
            '3月': city.values[2],
            全年總數: d3.sum(city.values)
        }))
    )

    const width = 600
    const height = 320

    const margin = {
        top: 20,
        right: 25,
        bottom: 45,
        left: 55
    }

    const innerWidth = width - margin.left - margin.right
    const innerHeight = height - margin.top - margin.bottom

    const svg = d3.select(svgRef.value)

    svg.selectAll('*').remove()

    svg
        .attr('viewBox', `0 0 ${width} ${height}`)
        .attr('width', '100%')
        .attr('height', height)


    // X 軸：固定 1～12 月

    const x = d3.scaleLinear()
        .domain([1, 12])
        .range([0, innerWidth])

    // Y 軸：依照目前篩選結果動態調整

    const targetData =
        trafficStore.selectedCities.length > 0 ||
        trafficStore.selectedCity !== '全部'
            ? data
            : nationalData

    const allValues = targetData.flatMap(city => city.values)

    const maxValue = d3.max(allValues) || 1

    const y = d3.scaleLinear()
        .domain([0, maxValue])
        .nice()
        .range([innerHeight, 0])

    const chart = svg.append('g')
        .attr('transform', `translate(${margin.left},${margin.top})`)

    // X 軸
    chart.append('g')
        .attr('transform', `translate(0,${innerHeight})`)
        .call(
        d3.axisBottom(x)
            .tickValues(d3.range(1, 13))
            .tickFormat(d => `${d}月`)
        )

    // Y 軸

    chart.append('g')
        .call(d3.axisLeft(y))

    // 網格線

    chart.append('g')
        .attr('class', 'grid')
        .call(
        d3.axisLeft(y)
            .tickSize(-innerWidth)
            .tickFormat('')
        )
        .selectAll('line')
        .attr('stroke', '#444')
        .attr('stroke-dasharray', '3,3')

    // 折線生成器

    const line = d3.line()
        .x((d, i) => x(i + 1))
        .y(d => y(d))

    // 繪製縣市折線
    // 使用與地圖相同的代表色

    chart.selectAll('.city-line')
        .data(data, d => d.name)
        .join(
        enter => enter.append('path')
            .attr('class', 'city-line'),
        update => update,
        exit => exit.remove()
        )
        .attr('fill', 'none')
        .attr('stroke', d => {
        const cityCode = cityCodeMap[d.name]
        return cityBaseColors[cityCode] || '#999999'
        })
        .attr('stroke-width', 2)
        .attr('d', d => line(d.values))
        .selectAll('title')
        .data(d => [d])
        .join('title')
        .text(d => d.name)
}

// 6. 載入資料

onMounted(async () => {
    try {
        // 透過 Pinia 載入共用資料
        await trafficStore.loadData()

        // 取得目前選擇的事故資料
        trafficData = trafficStore.currentAccidentData

        drawChart()

    } catch (error) {
        console.error('折線圖載入錯誤：', error)
    }
})

// 7. 監聽資料變化
watch(
    [
        () => trafficStore.selectedCity,
        () => trafficStore.selectedCities,
        () => trafficStore.selectedWeather,

        // 監聽事故類型與目前事故資料
        () => trafficStore.accidentType,
        () => trafficStore.currentAccidentData
    ],
    () => {
        console.log('折線圖：篩選條件變更')

        console.log('目前事故類型：',
            trafficStore.accidentType
        )

        console.log('目前單一縣市：',
            trafficStore.selectedCity
        )

        console.log('目前刷選縣市：',
            trafficStore.selectedCities
        )

        console.log('目前天候：',
            trafficStore.selectedWeather
        )

        // 更新目前使用的事故資料
        trafficData = trafficStore.currentAccidentData

        // 重新繪製折線圖
        drawChart()
    },
    { deep: true }
)


</script>


<style scoped>
.line-chart {
  width: 100%;
  height: 100%;
  padding: 12px;
  background: #1e1e1e;
  color: white;
  box-sizing: border-box;
}

.line-chart h3 {
  margin: 0 0 10px;
  font-size: 16px;
}

.line-chart svg {
  display: block;
  overflow: visible;
}

/* 縣市顏色圖例 */
.city-legend {
  display: flex;
  flex-wrap: wrap;
  gap: 10px 16px;
  justify-content: center;
  padding: 10px 15px;
  margin-top: 5px;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  white-space: nowrap;
}

.legend-color {
  width: 12px;
  height: 12px;
  border-radius: 3px;
  flex-shrink: 0;
}

/* D3 座標軸樣式 */
:deep(.domain),
:deep(.tick line) {
  stroke: #888;
}

:deep(.tick text) {
  fill: #ccc;
  font-size: 11px;
}

:deep(.grid .domain) {
  display: none;
}

.axis-description {
  display: flex;
  justify-content: center;
  gap: 30px;
  flex-wrap: wrap;
  margin-top: 8px;
  margin-bottom: 10px;
  font-size: 13px;
  color: #666;
}

.axis-description span {
  white-space: nowrap;
}
</style>