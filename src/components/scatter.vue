
<script setup>
import { useTrafficStore } from '../stores/trafficStore'
import { computed, ref, watch, onMounted } from 'vue'
import * as d3 from 'd3'

const store = useTrafficStore()

const svgRef = ref(null)

// 目前選取的縣市
const currentCity = computed(() => store.selectedCity)
const selectedCities = computed(() => store.selectedCities)
const selectedBudgetType = ref('全部')


// 縣市代碼與名稱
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

// 縣市代表色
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

// 反向建立縣市名稱 → 代碼
const cityCodeMap = Object.fromEntries(
  Object.entries(cityNameMap).map(([code, name]) => [
    name,
    code
  ])
)




// 散佈圖資料
const scatterData = computed(() => {
  if (!store.isDataLoaded || !store.budgetData) {
    return []
  }

  const budgetCities = store.budgetData.資料
  const accidentCities = store.cityAccidentData

  return Object.entries(budgetCities).map(([city, data]) => {

    const population = Number(data.人口數) || 0
    const accidentCount = Number(accidentCities[city]) || 0

    // 各項預算
    const budgetMap = {
      警政支出: Number(data.警政支出) || 0,
      經濟發展支出: Number(data.經濟發展支出) || 0,
      交通支出: Number(data.交通支出) || 0,
      環境保護支出: Number(data.環境保護支出) || 0
    }

    // 依照選擇的模式計算預算
    const totalBudget = selectedBudgetType.value === '全部'
      ? Object.values(budgetMap).reduce((sum, value) => sum + value, 0)
      : budgetMap[selectedBudgetType.value]

    // 人均預算
    const perCapitaBudget =
      population > 0 ? totalBudget / population : 0

    // 每十萬人事故數
    const accidentRate =
      population > 0
        ? accidentCount / population * 100000
        : 0

    return {
      city,
      population,
      totalBudget,
      perCapitaBudget,
      accidentCount,
      accidentRate
    }
  })
})

// 依照目前選取縣市篩選
const selectedScatterData = computed(() => {
  // 有多縣市刷選時，保留全部圓點
  // 才能讓未選取的圓點變暗
  if (selectedCities.value.length > 0) {
    return scatterData.value
  }

  // 沒有刷選時，維持原本單一縣市篩選
  return scatterData.value.filter(item =>
    currentCity.value === '全部' ||
    item.city === currentCity.value
  )
})

// 繪製散佈圖
function drawChart() {
  if (!svgRef.value) return

  const data = selectedScatterData.value

  const width = 750
  const height = 450

  const margin = {
    top: 30,
    right: 40,
    bottom: 75,
    left: 85
  }

  const innerWidth = width - margin.left - margin.right
  const innerHeight = height - margin.top - margin.bottom

  const svg = d3.select(svgRef.value)

  svg.selectAll('*').remove()

  svg
    .attr('viewBox', `0 0 ${width} ${height}`)
    .attr('width', '100%')
    .attr('height', '100%')

  if (data.length === 0) return

  const chart = svg.append('g')
    .attr('transform', `translate(${margin.left},${margin.top})`)

  // 建立裁切範圍，限制圖表內容不能超出座標軸
  svg.append('defs')
    .append('clipPath')
    .attr('id', 'scatter-clip')
    .append('rect')
    .attr('width', innerWidth)
    .attr('height', innerHeight)
  
  let activeXScale
  let activeYScale

  // 建立 Zoom
  const zoom = d3.zoom()
    .filter(event => {

        // 滾輪：放大縮小
        if (event.type === 'wheel') {
          return true
        }

        // 中鍵按下：移動圖表
        if (event.type === 'mousedown') {
          return event.button === 1
        }

        return false
      })
    .scaleExtent([1, 10]) // 最小 1 倍，最大 10 倍
    .extent([[0, 0], [innerWidth, innerHeight]])
    .translateExtent([
      [0, 0],
      [innerWidth, innerHeight]
    ])
    .on('zoom', (event) => {
      const transform = event.transform

      activeXScale = transform.rescaleX(xScale)
      activeYScale = transform.rescaleY(yScale)

      xAxis.call(
        d3.axisBottom(activeXScale)
          .ticks(7)
          .tickFormat(d3.format(',.0f'))
      )

      yAxis.call(
        d3.axisLeft(activeYScale)
      )

      // 更新圓點位置
      dotGroup.selectAll('.dot')
        .attr('cx', d => activeXScale(d.perCapitaBudget))
        .attr('cy', d => activeYScale(d.accidentRate))

      // 隱藏 Brush 框框，但不清除縣市選取
      if (brushGroup) {
        brushGroup.selectAll('.selection, .handle')
          .style('display', 'none')
      }
    })

  svg.call(zoom)

  // X 軸範圍
  let xDomain = d3.extent(data, d => d.perCapitaBudget)

  if (xDomain[0] === xDomain[1]) {
    xDomain = [xDomain[0] - 1, xDomain[1] + 1]
  }

  // Y 軸範圍
  let yDomain = d3.extent(data, d => d.accidentRate)

  if (yDomain[0] === yDomain[1]) {
    yDomain = [Math.max(0, yDomain[0] - 1), yDomain[1] + 1]
  }

  // X 軸比例尺
  const xScale = d3.scaleLinear()
    .domain(xDomain)
    .nice()
    .range([0, innerWidth])

  // Y 軸比例尺
  const yScale = d3.scaleLinear()
    .domain([0, yDomain[1] * 1.1 || 1])
    .nice()
    .range([innerHeight, 0])


  activeXScale = xScale
  activeYScale = yScale


  // 圓點大小：依人口數調整
  const sizeScale = d3.scaleSqrt()
    .domain([
      0,
      d3.max(data, d => d.population) || 1
    ])
    .range([5, 24])

  // X 軸
  const xAxis = chart.append('g')
    .attr('transform', `translate(0,${innerHeight})`)
    .call(d3.axisBottom(xScale)
      .ticks(7)
      .tickFormat(d3.format(',.0f'))
    )

  // Y 軸
  const yAxis = chart.append('g')
    .call(d3.axisLeft(yScale))

  // X 軸標題
  chart.append('text')
    .attr('x', innerWidth / 2)
    .attr('y', innerHeight + 55)
    .attr('text-anchor', 'middle')
    .attr('fill', 'currentColor')
    .style('font-size', '14px')
    .text('人均預算（元／人）')

  // Y 軸標題
  chart.append('text')
    .attr('transform', 'rotate(-90)')
    .attr('x', -innerHeight / 2)
    .attr('y', -60)
    .attr('text-anchor', 'middle')
    .attr('fill', 'currentColor')
    .style('font-size', '14px')
    .text('每十萬人事故數')


  const dotGroup = chart.append('g')
    .attr('clip-path', 'url(#scatter-clip)')

  dotGroup.selectAll('.dot')
    .data(data)
    .join('circle')
    .attr('class', 'dot')
    .attr('cx', d => xScale(d.perCapitaBudget))
    .attr('cy', d => yScale(d.accidentRate))
    .attr('r', d => sizeScale(d.population))
    .attr('fill', d => {
      const cityCode = cityCodeMap[d.city]
      return cityBaseColors[cityCode] || '#999999'
    })
    .attr('fill-opacity', d => {
      if (selectedCities.value.length === 0) {
        return 0.65
      }

      return selectedCities.value.includes(d.city)
        ? 0.85
        : 0.08
    })
    .attr('stroke-opacity', d => {
      if (selectedCities.value.length === 0) {
        return 1
      }

      return selectedCities.value.includes(d.city)
        ? 1
        : 0.08
    })
    .attr('stroke-width', 1.5)
    .style('cursor', 'pointer')
    .append('title')
    .text(d =>
      `${d.city}
  人口：${d3.format(',')(d.population)} 人
  事故數：${d3.format(',')(d.accidentCount)} 件
  人均預算：${d3.format(',.0f')(d.perCapitaBudget)} 元
  每十萬人事故涉入人次：${d3.format(',.2f')(d.accidentRate)} 件`
    )
  

  // =====================================
  // Brush 刷選功能
  // =====================================
  let brushGroup
  const brush = d3.brush()
    .extent([
      [0, 0],
      [innerWidth, innerHeight]
    ])
    .on('start', () => {
      brushGroup.selectAll('.selection, .handle')
        .style('display', null)
    })
    .on('end', (event) => {

      const selection = event.selection

      // 沒有選取範圍：清除刷選
      if (!selection) {
        store.clearCities()

        dotGroup.selectAll('.dot')
          .attr('fill-opacity', d =>
            selectedCities.value.length === 0
              ? 0.65
              : selectedCities.value.includes(d.city)
                ? 0.85
                : 0.08
            )
          .attr('stroke-opacity', d =>
            selectedCities.value.length === 0
              ? 1
              : selectedCities.value.includes(d.city)
                ? 1
                : 0.08
            )

        return
      }

      const [[x0, y0], [x1, y1]] = selection

      // 找出框選範圍內的縣市
      const selected = data.filter(d => {

        const x = activeXScale(d.perCapitaBudget)
        const y = activeYScale(d.accidentRate)

        return (
          x >= x0 &&
          x <= x1 &&
          y >= y0 &&
          y <= y1
        )
      })

      const cities = selected.map(d => d.city)

      // 更新 Pinia
      store.setCities(cities)

      // 更新圓點透明度
      dotGroup.selectAll('.dot')
        .attr('fill-opacity', d =>
          cities.includes(d.city) ? 0.85 : 0.08
        )
        .attr('stroke-opacity', d =>
          cities.includes(d.city) ? 1 : 0.08
        )
    })

  // 加入 Brush 圖層
  brushGroup = chart.append('g')
    .attr('class', 'brush')
    .call(brush)

}

function updateDotOpacity() {
  if (!svgRef.value) return

  const dots = d3.select(svgRef.value)
    .selectAll('.dot')

  dots
    .attr('fill-opacity', d => {
      if (selectedCities.value.length === 0) {
        return 0.65
      }

      return selectedCities.value.includes(d.city)
        ? 0.85
        : 0.08
    })
    .attr('stroke-opacity', d => {
      if (selectedCities.value.length === 0) {
        return 1
      }

      return selectedCities.value.includes(d.city)
        ? 1
        : 0.08
    })
}

// 元件載入後繪製
onMounted(() => {
  drawChart()
})

// 資料或篩選條件改變時重新繪製
watch(
  [
    scatterData,
    currentCity,
    () => store.accidentType
  ],
  () => {
    drawChart()
  },
  {
    deep: true,
    flush: 'post'
  }
)

watch(
  selectedCities,
  () => {
    updateDotOpacity()
  },
  { deep: true, flush: 'post' }
)


</script>

<template>
  <div class="scatter-container">
    <h3>人均預算與交通事故關係</h3>

    <div class="budget-selector">
      <label>預算類型：</label>

      <select v-model="selectedBudgetType">
        <option value="全部">全部預算</option>
        <option value="警政支出">警政支出</option>
        <option value="經濟發展支出">經濟發展支出</option>
        <option value="交通支出">交通支出</option>
        <option value="環境保護支出">環境保護支出</option>
      </select>
    </div>

    <div class="chart-info">
      <span>目前縣市：{{ currentCity }}</span>
      <span>資料筆數：{{ selectedScatterData.length }}</span>
    </div>

    <div class="accident-switch">
      <button
        v-for="item in [
          { label: 'A1 + A2', value: 'A1_A2' },
          { label: 'A1', value: 'A1' },
          { label: 'A2', value: 'A2' }
        ]"
        :key="item.value"
        :class="{ active: store.accidentType === item.value }"
        @click="store.setAccidentType(item.value)"
      >
        {{ item.label }}
      </button>
    </div>

    <svg ref="svgRef"></svg>

    <div class="chart-legend">
      <span>● 圓點大小代表人口數</span>
      <span>↔️ X 軸：各縣市人均預算（元／人）</span>
      <span>↕️ Y 軸：事故涉入率（人次／每十萬人）</span>
    </div>
  </div>
</template>

<style scoped>
.scatter-container {
  width: 100%;
  min-width: 0;
  min-height: 100%;
  display: flex;
  flex-direction: column;
}

.scatter-container svg {
  display: block;
  width: 100%;
  overflow: visible;
  margin-top: 0;
  cursor: grab;
}

.chart-info {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8px;
  font-size: 13px;
}

svg {
  display: block;
  width: 100%;
  overflow: visible;
}

.scatter-container svg {
  cursor: grab;
}

.scatter-container svg:active {
  cursor: grabbing;
}

.accident-switch {
  display: flex;
  gap: 8px;
}

.accident-switch button {
  padding: 6px 14px;
  border: 1px solid #ccc;
  border-radius: 6px;
  background: white;
  color: #333; /* 新增：未選取時使用深色文字 */
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: 0.2s;
}

.accident-switch button:hover {
  background: #eaf2fc;
  border-color: #3478c7;
}

.accident-switch button.active {
  background: #3478c7;
  color: white;
  border-color: #3478c7;
}

.chart-legend {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
  width: 100%;
  box-sizing: border-box;
  margin-top: 0;
  padding: 5px 15px;
  font-size: 13px;
  color: #888;
  line-height: 1.5;
  background: transparent;
  text-align: center;
}

.chart-legend span {
  display: block;
  white-space: normal;
}

</style>
