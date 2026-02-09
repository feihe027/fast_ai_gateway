<template>
  <div>
    <div class="page-header">
      <h1>Gateway Keys</h1>
      <el-button type="primary" @click="dialogVisible = true">Create Key</el-button>
    </div>

    <el-table :data="keys" style="width: 100%">
      <el-table-column prop="id" label="ID" width="80" />
      <el-table-column prop="name" label="Name" />
      <el-table-column prop="key" label="Key" width="300" />
      <el-table-column prop="allowed_models" label="Allowed Models">
        <template #default="scope">
          {{ scope.row.allowed_models ? scope.row.allowed_models.join(', ') : 'All' }}
        </template>
      </el-table-column>
      <el-table-column prop="is_active" label="Active">
         <template #default="scope">
            <el-tag :type="scope.row.is_active ? 'success' : 'danger'">{{ scope.row.is_active }}</el-tag>
         </template>
      </el-table-column>
      <el-table-column label="Actions">
        <template #default="scope">
          <el-button type="danger" size="small" @click="deleteKey(scope.row.id)">Delete</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" title="Create Gateway Key">
      <el-form :model="form">
        <el-form-item label="Name">
          <el-input v-model="form.name" />
        </el-form-item>
        <el-form-item label="Allowed Models (comma separated)">
          <el-input v-model="form.allowed_models_str" placeholder="e.g. gpt-4, claude-3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">Cancel</el-button>
          <el-button type="primary" @click="createKey">Create</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, reactive } from 'vue'
import api from '../api'

const keys = ref([])
const dialogVisible = ref(false)
const form = reactive({
  name: '',
  allowed_models_str: ''
})

const fetchKeys = async () => {
  const res = await api.get('/keys')
  keys.value = res.data
}

const createKey = async () => {
  const allowed = form.allowed_models_str ? form.allowed_models_str.split(',').map(s => s.trim()).filter(s => s.length > 0) : []
  await api.post('/keys', {
    name: form.name,
    allowed_models: allowed,
    is_active: true
  })
  dialogVisible.value = false
  form.name = ''
  form.allowed_models_str = ''
  fetchKeys()
}

const deleteKey = async (id: number) => {
  if(confirm('Are you sure?')) {
    await api.delete(`/keys/${id}`)
    fetchKeys()
  }
}

onMounted(fetchKeys)
</script>

<style scoped>
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}
</style>
