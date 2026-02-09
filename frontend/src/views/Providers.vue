<template>
  <div>
    <div class="page-header">
      <h1>Providers & Models</h1>
      <div>
        <el-button type="primary" @click="providerDialogVisible = true">Add Provider</el-button>
        <el-button type="success" @click="configDialogVisible = true">Add Model Config</el-button>
      </div>
    </div>

    <h2>Providers</h2>
    <el-table :data="providers" style="width: 100%; margin-bottom: 30px;">
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="name" label="Name" />
      <el-table-column prop="base_url" label="Base URL" />
      <el-table-column prop="is_active" label="Active">
          <template #default="scope">
            <el-tag :type="scope.row.is_active ? 'success' : 'danger'">{{ scope.row.is_active }}</el-tag>
         </template>
      </el-table-column>
       <el-table-column label="Actions">
        <template #default="scope">
          <el-button type="danger" size="small" @click="deleteProvider(scope.row.id)">Delete</el-button>
        </template>
      </el-table-column>
    </el-table>

    <h2>Model Routing Config</h2>
    <el-table :data="configs" style="width: 100%">
      <el-table-column prop="id" label="ID" width="60" />
      <el-table-column prop="virtual_model" label="Virtual Model" />
      <el-table-column prop="real_model" label="Real Model" />
      <el-table-column prop="provider_id" label="Provider ID" />
      <el-table-column prop="priority" label="Priority (0=High)" />
      <el-table-column prop="weight" label="Weight" />
       <el-table-column label="Actions">
        <template #default="scope">
          <el-button type="danger" size="small" @click="deleteConfig(scope.row.id)">Delete</el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- Provider Dialog -->
    <el-dialog v-model="providerDialogVisible" title="Add Provider">
      <el-form :model="providerForm">
        <el-form-item label="Name">
          <el-input v-model="providerForm.name" />
        </el-form-item>
        <el-form-item label="Base URL">
          <el-input v-model="providerForm.base_url" />
        </el-form-item>
        <el-form-item label="API Key">
          <el-input v-model="providerForm.api_key" type="password" show-password />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="providerDialogVisible = false">Cancel</el-button>
        <el-button type="primary" @click="createProvider">Create</el-button>
      </template>
    </el-dialog>

    <!-- Config Dialog -->
    <el-dialog v-model="configDialogVisible" title="Add Model Config">
      <el-form :model="configForm">
        <el-form-item label="Virtual Model Name">
          <el-input v-model="configForm.virtual_model" placeholder="e.g. gpt-4" />
        </el-form-item>
        <el-form-item label="Provider">
           <el-select v-model="configForm.provider_id" placeholder="Select">
            <el-option v-for="p in providers" :key="p.id" :label="p.name" :value="p.id" />
           </el-select>
        </el-form-item>
        <el-form-item label="Real Model Name">
          <el-input v-model="configForm.real_model" placeholder="e.g. gpt-4-0613" />
        </el-form-item>
        <el-form-item label="Priority">
          <el-input-number v-model="configForm.priority" :min="0" />
        </el-form-item>
        <el-form-item label="Weight">
          <el-input-number v-model="configForm.weight" :min="1" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="configDialogVisible = false">Cancel</el-button>
        <el-button type="primary" @click="createConfig">Create</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, reactive } from 'vue'
import { ElMessage } from 'element-plus'
import api from '../api'

type Provider = {
  id: number
  name: string
  base_url: string
  is_active: boolean
}

type ModelConfig = {
  id: number
  virtual_model: string
  real_model: string
  provider_id: number
  priority: number
  weight: number
}

const providers = ref<Provider[]>([])
const configs = ref<ModelConfig[]>([])
const providerDialogVisible = ref(false)
const configDialogVisible = ref(false)

const providerForm = reactive<{
  name: string
  base_url: string
  api_key: string
}>({
  name: '',
  base_url: '',
  api_key: ''
})

const configForm = reactive<{
  virtual_model: string
  provider_id: number | null
  real_model: string
  priority: number
  weight: number
}>({
  virtual_model: '',
  provider_id: null,
  real_model: '',
  priority: 0,
  weight: 1
})

const fetchData = async () => {
  const pRes = await api.get('/providers')
  providers.value = pRes.data
  const cRes = await api.get('/model-configs')
  configs.value = cRes.data
}

const createProvider = async () => {
  if (!providerForm.name || !providerForm.base_url || !providerForm.api_key) {
    ElMessage.error('Please fill in all fields')
    return
  }
  try {
    await api.post('/providers', providerForm)
    ElMessage.success('Provider created successfully')
    providerDialogVisible.value = false
    // Clear form
    providerForm.name = ''
    providerForm.base_url = ''
    providerForm.api_key = ''
    fetchData()
  } catch (error: any) {
    console.error(error)
    ElMessage.error(error.response?.data?.detail || 'Failed to create provider')
  }
}

const createConfig = async () => {
  if (!configForm.virtual_model || !configForm.real_model || !configForm.provider_id) {
     ElMessage.error('Please fill in required fields')
     return
  }
  try {
    await api.post('/model-configs', configForm)
    ElMessage.success('Config created successfully')
    configDialogVisible.value = false
    // Clear form
    configForm.virtual_model = ''
    configForm.real_model = ''
    configForm.provider_id = null
    configForm.priority = 0
    configForm.weight = 1
    fetchData()
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || 'Failed to create config')
  }
}

const deleteProvider = async (id: number) => {
    if(confirm('Delete provider?')) {
        await api.delete(`/providers/${id}`)
        fetchData()
    }
}

const deleteConfig = async (id: number) => {
    if(confirm('Delete config?')) {
        await api.delete(`/model-configs/${id}`)
        fetchData()
    }
}

onMounted(fetchData)
</script>

<style scoped>
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}
</style>
