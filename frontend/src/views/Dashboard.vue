<template>
  <div>
    <h2 class="dashboard-title">Dashboard</h2>
    <el-row :gutter="20">
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <template #header>
            <div class="card-header">
              <el-icon><Odometer /></el-icon>
              <span>Total Requests</span>
            </div>
          </template>
          <div class="stat-value">{{ stats.total_requests }}</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <template #header>
            <div class="card-header">
              <el-icon><Key /></el-icon>
              <span>Active Keys</span>
            </div>
          </template>
          <div class="stat-value">{{ stats.active_keys }}</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <template #header>
            <div class="card-header">
              <el-icon><Coin /></el-icon>
              <span>Total Tokens</span>
            </div>
          </template>
          <div class="stat-value">{{ stats.total_tokens }}</div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" class="stat-card">
          <template #header>
            <div class="card-header">
              <el-icon><Timer /></el-icon>
              <span>Avg Latency (ms)</span>
            </div>
          </template>
          <div class="stat-value">{{ stats.avg_latency }}</div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px;">
        <el-col :span="12">
            <el-card shadow="hover" class="chart-card">
                <template #header>
                    <div class="card-header" style="display: flex; justify-content: space-between; align-items: center;">
                        <span>Request Trend (Last 30 Days)</span>
                        <el-radio-group v-model="trendInterval" size="small" @change="updateTrendChart">
                            <el-radio-button label="hour">Hourly</el-radio-button>
                            <el-radio-button label="day">Daily</el-radio-button>
                        </el-radio-group>
                    </div>
                </template>
                <div id="chart" style="width: 100%; height: 350px;"></div>
            </el-card>
        </el-col>
        <el-col :span="12">
            <el-card shadow="hover" class="chart-card">
                <template #header>
                    <div class="card-header">
                        <span>Token Usage by Model</span>
                    </div>
                </template>
                <div id="modelChart" style="width: 100%; height: 350px;"></div>
            </el-card>
        </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, reactive } from 'vue'
import { Odometer, Key, Coin, Timer } from '@element-plus/icons-vue'
import * as echarts from 'echarts'
import api from '../api'

const stats = reactive({
  total_requests: 0,
  active_keys: 0,
  total_tokens: 0,
  avg_latency: 0
})

const trendInterval = ref('day')
let trendChartInstance: any = null

const fetchStats = async () => {
  try {
    const res = await api.get('/dashboard/stats')
    Object.assign(stats, res.data)
  } catch (e) {
    console.error("Failed to fetch stats", e)
  }
}

const updateTrendChart = async () => {
    try {
        const days = 30
        const interval = trendInterval.value
        
        const resTrend = await api.get(`/dashboard/stats/chart?days=${days}&interval=${interval}`)
        const trendData = resTrend.data
        
        if (!trendChartInstance) {
             const chartDom = document.getElementById('chart')
             trendChartInstance = echarts.init(chartDom)
        }
        
        trendChartInstance.setOption({
            tooltip: { trigger: 'axis' },
            xAxis: { type: 'category', data: trendData.map((item: any) => item.date) },
            yAxis: { type: 'value' },
            series: [{
                data: trendData.map((item: any) => item.count),
                type: 'line',
                smooth: true,
                areaStyle: {},
                name: 'Requests'
            }, {
                data: trendData.map((item: any) => item.tokens),
                type: 'line', // Changed from bar to line
                smooth: true,
                name: 'Tokens',
                yAxisIndex: 0 
            }]
        })
    } catch (e) {
        console.error("Failed to update trend chart", e)
    }
}

const initCharts = async () => {
    try {
        // Trend Chart
        await updateTrendChart()

        // Model Chart
        const resModel = await api.get('/dashboard/stats/models')
        const modelData = resModel.data
        
        const modelChartDom = document.getElementById('modelChart')
        const myModelChart = echarts.init(modelChartDom)
        
        myModelChart.setOption({
             tooltip: { trigger: 'item' },
             legend: { top: '5%', left: 'center' },
             series: [
                 {
                     name: 'Tokens',
                     type: 'pie',
                     radius: ['40%', '70%'],
                     avoidLabelOverlap: false,
                     itemStyle: {
                         borderRadius: 10,
                         borderColor: '#fff',
                         borderWidth: 2
                     },
                     label: { show: false, position: 'center' },
                     emphasis: {
                         label: { show: true, fontSize: 20, fontWeight: 'bold' }
                     },
                     labelLine: { show: false },
                     data: modelData.map((item: any) => ({ value: item.tokens, name: item.model }))
                 }
             ]
        })
        
        window.addEventListener('resize', () => {
            if (trendChartInstance) trendChartInstance.resize()
            myModelChart.resize()
        })
    } catch (e) {
        console.error("Failed to load charts", e)
    }
}

onMounted(() => {
    fetchStats()
    initCharts()
})
</script>

<style scoped>
.dashboard-title {
    margin-top: 0;
    margin-bottom: 20px;
    color: #303133;
}
.card-header {
    display: flex;
    align-items: center;
    gap: 10px;
    font-weight: 600;
    color: #606266;
}
.stat-value {
  font-size: 28px;
  font-weight: bold;
  color: #303133;
  margin-top: 10px;
}
</style>
