<script setup>
import Scatter from './components/scatter.vue'
import Traffic from './components/traffic.vue'
import LineChart from './components/line.vue'

import { onMounted } from 'vue'
import { useTrafficStore } from './stores/trafficStore'

const trafficStore = useTrafficStore()

onMounted(async () => {
  await trafficStore.loadData()
})
</script>

<template>
  <div class="dashboard">

    <div class="scatter-panel">
      <Scatter />
    </div>

    <div class="map-panel">
      <Traffic />
    </div>

    <div class="line-panel">
      <LineChart />
    </div>

  </div>
</template>

<style>
html,
body,
#app {
  width: 100%;
  height: 100%;
  margin: 0;
}

.dashboard {
  display: grid;

  /* 左：散佈圖、中：地圖、右：趨勢圖 */
  grid-template-columns: 1.3fr 1.4fr 1.3fr;
  grid-template-rows: 1fr;

  gap: 12px;
  width: 100%;
  height: 100vh;

  padding: 12px;
  box-sizing: border-box;
  background: #121212;
}

.scatter-panel {
  grid-column: 1;
  grid-row: 1;
  min-width: 0;
  min-height: 0;
  overflow: hidden;

  border: 2px solid #2196F3;
  border-radius: 8px;
}

.map-panel {
  grid-column: 2;
  grid-row: 1;
  min-width: 0;
  min-height: 0;
  overflow: hidden;

  border: 2px solid #4CAF50;
  border-radius: 8px;
}

.line-panel {
  grid-column: 3;
  grid-row: 1;
  min-width: 0;
  min-height: 0;
  overflow: hidden;

  border: 2px solid #FF9800;
  border-radius: 8px;
}
</style>