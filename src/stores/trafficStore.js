

import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

import {
  loadAccidentData,
  getCityAccidentData
} from '../stores/accidentData'

import {
  loadBudgetData
} from '../stores/budgetData'

export const useTrafficStore = defineStore('traffic', () => {

  // =================================
  // 1. 原本的互動狀態
  // =================================

  const selectedCity = ref('全部')
  const selectedCityCode = ref(null)
  const selectedCities = ref([])

  const selectedTown = ref('全部')
  const selectedTownId = ref(null)

  const selectedMonths = ref([1, 12])
  const selectedWeather = ref('全部')

  // 事故類型：預設 A1 + A2
  const accidentType = ref('A1_A2')

  // 選取單一縣市
  function setCity(city, cityCode = null) {
    selectedCity.value = city
    selectedCityCode.value = cityCode

    selectedCities.value = []

    selectedTown.value = '全部'
    selectedTownId.value = null
  }

  // 選取鄉鎮
  function setTown(city, cityCode, town, townId) {
    selectedCity.value = city
    selectedCityCode.value = cityCode

    selectedCities.value = []

    selectedTown.value = town
    selectedTownId.value = String(townId)
  }

  // 設定散佈圖刷選的多個縣市
  function setCities(cities) {
    selectedCities.value = [...cities]

    selectedCity.value = '全部'
    selectedCityCode.value = null

    selectedTown.value = '全部'
    selectedTownId.value = null
  }

  // 清除散佈圖多縣市框選
  function clearCities() {
    selectedCities.value = []
  }

  // 更新月份
  function setMonths(months) {
    selectedMonths.value = months
  }

  // 更新天氣
  function setWeather(weather) {
    selectedWeather.value = weather
  }


  // =================================
  // 2. 事故資料
  // =================================

  const A1Data = ref([])
  const A2Data = ref([])
  const A1A2Data = ref([])

  // 切換事故類型
  function setAccidentType(type) {
    const validTypes = ['A1', 'A2', 'A1_A2']

    if (!validTypes.includes(type)) {
      console.warn('無效的事故類型：', type)
      return
    }

    accidentType.value = type
  }

  // 依照目前事故類型取得資料
  const currentAccidentData = computed(() => {
    switch (accidentType.value) {
      case 'A1':
        return A1Data.value

      case 'A2':
        return A2Data.value

      case 'A1_A2':
      default:
        return A1A2Data.value
    }
  })

  // 依照目前事故類型、天氣、月份
  // 加總成縣市事故資料
  const cityAccidentData = computed(() => {

    if (currentAccidentData.value.length === 0) {
      return {}
    }

    return getCityAccidentData(
      currentAccidentData.value,
      selectedWeather.value,
      selectedMonths.value
    )
  })


  // =================================
  // 3. 預算與人口資料
  // =================================

  const budgetData = ref(null)


  // =================================
  // 4. 資料載入狀態
  // =================================

  const isDataLoaded = ref(false)

  // 防止多個元件同時呼叫 loadData()，造成重複載入
  let loadingPromise = null

  async function loadData() {
    if (isDataLoaded.value) return

    // 如果正在載入，就共用同一個 Promise
    if (loadingPromise) {
      return loadingPromise
    }

    loadingPromise = (async () => {
      try {
        const [accident, budget] = await Promise.all([
          loadAccidentData(),
          loadBudgetData()
        ])

        A1Data.value = accident.A1
        A2Data.value = accident.A2
        A1A2Data.value = accident.A1_A2

        budgetData.value = budget

        isDataLoaded.value = true

        console.log('事故、預算及人口資料載入完成')

      } catch (error) {
        console.error('資料載入失敗：', error)
        throw error

      } finally {
        loadingPromise = null
      }
    })()

    return loadingPromise
  }


  // =================================
  // 5. 統一回傳
  // =================================

  return {

    // 原本狀態
    selectedCity,
    selectedCityCode,
    selectedCities,
    selectedTown,
    selectedTownId,
    selectedMonths,
    selectedWeather,

    // 原本方法
    setCity,
    setTown,
    setMonths,
    setWeather,
    setCities,
    clearCities,

    // 事故資料
    A1Data,
    A2Data,
    A1A2Data,

    accidentType,
    setAccidentType,

    currentAccidentData,
    cityAccidentData,

    // 預算資料
    budgetData,

    // 載入功能
    isDataLoaded,
    loadData
  }
})






// import { defineStore } from 'pinia'
// import { ref, computed } from 'vue'

// import {
//   loadAccidentData,
//   getCityAccidentData
// } from '../stores/accidentData'

// import {
//   loadBudgetData
// } from '../stores/budgetData'

// export const useTrafficStore = defineStore('traffic', () => {

//   // =================================
//   // 1. 原本的互動狀態
//   // =================================

//   const selectedCity = ref('全部')
//   const selectedCityCode = ref(null)
//   const selectedCities = ref([])

//   const selectedTown = ref('全部')
//   const selectedTownId = ref(null)

//   const selectedMonths = ref([1, 12])
//   const selectedWeather = ref('全部')

//   const accidentType = ref('A1_A2')

  
//   // 選取單一縣市
//   function setCity(city, cityCode = null) {
//     selectedCity.value = city
//     selectedCityCode.value = cityCode

//     // 清除散佈圖多縣市框選
//     selectedCities.value = []

//     // 清除鄉鎮篩選
//     selectedTown.value = '全部'
//     selectedTownId.value = null
//   }

//   // 選取鄉鎮
//   function setTown(city, cityCode, town, townId) {
//     selectedCity.value = city
//     selectedCityCode.value = cityCode

//     // 地圖選取時，清除散佈圖的多縣市框選
//     selectedCities.value = []

//     selectedTown.value = town
//     selectedTownId.value = String(townId)
//   }

//   // 設定散佈圖刷選的多個縣市
//   function setCities(cities) {
//     selectedCities.value = [...cities]

//     // 多縣市框選時，取消單一縣市及鄉鎮篩選
//     selectedCity.value = '全部'
//     selectedCityCode.value = null

//     selectedTown.value = '全部'
//     selectedTownId.value = null
//   }

//   // 清除散佈圖多縣市框選
//   function clearCities() {
//     selectedCities.value = []
//   }


//   // 更新月份
//   function setMonths(months) {
//     selectedMonths.value = months
//   }

//   // 更新天氣
//   function setWeather(weather) {
//     selectedWeather.value = weather
//   }



//   // =================================
//   // 2. 新增：事故資料
//   // =================================

//   const A1Data = ref([])
//   const A2Data = ref([])
//   const A1A2Data = ref([])

//   const cityAccidentData = computed(() => {
//     if (A1A2Data.value.length === 0) {
//       return {}
//     }

//     return getCityAccidentData(
//       A1A2Data.value,
//       selectedWeather.value,
//       selectedMonths.value
//     )
//   })


//   // =================================
//   // 3. 新增：預算與人口資料
//   // =================================

//   const budgetData = ref(null)


//   // =================================
//   // 4. 資料載入狀態
//   // =================================

//   const isDataLoaded = ref(false)

//   async function loadData() {
//     if (isDataLoaded.value) return

//     try {
//       const [accident, budget] = await Promise.all([
//         loadAccidentData(),
//         loadBudgetData()
//       ])

//       A1Data.value = accident.A1
//       A2Data.value = accident.A2
//       A1A2Data.value = accident.A1_A2

//       cityAccidentData.value =
//         getCityAccidentData(accident.A1_A2)

//       budgetData.value = budget

//       isDataLoaded.value = true

//       console.log('事故、預算及人口資料載入完成')

//     } catch (error) {
//       console.error('資料載入失敗：', error)
//       throw error
//     }
//   }



//   // =================================
//   // 5. 統一回傳
//   // =================================

//   return {
//     // 原本狀態
//     selectedCity,
//     selectedCityCode,
//     selectedCities,
//     selectedTown,
//     selectedTownId,
//     selectedMonths,
//     selectedWeather,

//     // 原本方法
//     setCity,
//     setTown,
//     setMonths,
//     setWeather,
//     setCities,
//     clearCities,


//     // 新增事故資料
//     A1Data,
//     A2Data,
//     A1A2Data,
//     cityAccidentData,

//     accidentType,
//     setAccidentType,

//     // 新增預算資料
//     budgetData,

//     // 載入功能
//     isDataLoaded,
//     loadData
//   }
// })





























// import { defineStore } from 'pinia'
// import { ref } from 'vue'

// export const useTrafficStore = defineStore('traffic', () => {

//   // 縣市資訊
//   const selectedCity = ref('全部')
//   const selectedCityCode = ref(null)

//   // 鄉鎮資訊
//   const selectedTown = ref('全部')
//   const selectedTownId = ref(null)

//   // 篩選條件
//   const selectedMonths = ref([1, 12])
//   const selectedWeather = ref('全部')

//   // 選取縣市
//   function setCity(city, cityCode = null) {
//     selectedCity.value = city
//     selectedCityCode.value = cityCode

//     // 更換縣市時清除原本鄉鎮
//     selectedTown.value = '全部'
//     selectedTownId.value = null
//   }

//   // 選取鄉鎮
//   function setTown(city, cityCode, town, townId) {
//     selectedCity.value = city
//     selectedCityCode.value = cityCode

//     selectedTown.value = town
//     selectedTownId.value = String(townId)
//   }

//   // 更新月份
//   function setMonths(months) {
//     selectedMonths.value = months
//   }

//   // 更新天氣
//   function setWeather(weather) {
//     selectedWeather.value = weather
//   }

//   return {
//     selectedCity,
//     selectedCityCode,
//     selectedTown,
//     selectedTownId,
//     selectedMonths,
//     selectedWeather,
//     setCity,
//     setTown,
//     setMonths,
//     setWeather
//   }
// })