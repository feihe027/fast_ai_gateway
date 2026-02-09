<template>
  <div>
    <h1>Request Logs</h1>
    <el-table :data="logs" style="width: 100%">
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="created_at" label="Time" width="180">
        <template #default="scope">
            {{ new Date(scope.row.created_at).toLocaleString() }}
        </template>
      </el-table-column>
      <el-table-column prop="request_model" label="Model" width="120" />
      <el-table-column prop="key_name" label="Key Name" width="120" />
      <el-table-column prop="provider_name" label="Provider" width="120" />
      <el-table-column prop="latency_ms" label="Latency (ms)" width="100">
         <template #default="scope">
            {{ scope.row.latency_ms.toFixed(2) }}
        </template>
      </el-table-column>
      <el-table-column prop="status_code" label="Status" width="80">
          <template #default="scope">
            <el-tag :type="scope.row.status_code === 200 ? 'success' : 'danger'">{{ scope.row.status_code }}</el-tag>
         </template>
      </el-table-column>
      <el-table-column prop="prompt" label="Prompt" show-overflow-tooltip />
      <el-table-column prop="completion" label="Response" show-overflow-tooltip />
    </el-table>
    <el-pagination
      v-if="total > 0"
      layout="prev, pager, next"
      :total="total"
      :page-size="pageSize"
      v-model:current-page="currentPage"
      @current-change="handlePageChange"
      style="margin-top: 20px; justify-content: flex-end"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import api from '../api'

const logs = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(20)

const fetchLogs = async (page = 1) => {
  const skip = (page - 1) * pageSize.value
  const res = await api.get('/logs', {
    params: {
      skip,
      limit: pageSize.value
    }
  })
  
  if (res.data.items) {
      logs.value = res.data.items
      total.value = res.data.total
  } else {
      // Fallback for old API if needed (though we updated it)
      logs.value = res.data
  }
}

const handlePageChange = (val: number) => {
  fetchLogs(val)
}

onMounted(() => fetchLogs(1))
</script>
