<template>
  <div class="security-container">
    <div class="page-header">
      <h2>Security Management</h2>
    </div>

    <el-tabs v-model="activeTab" class="security-tabs">
      <!-- IP Rules Tab -->
      <el-tab-pane label="IP Whitelist/Blacklist" name="ip">
        <div class="tab-actions">
          <el-button type="primary" @click="ipDialogVisible = true">Add IP Rule</el-button>
        </div>
        <el-table :data="ipRules" style="width: 100%">
          <el-table-column prop="ip" label="IP Address" width="180" />
          <el-table-column prop="type" label="Type" width="120">
            <template #default="scope">
              <el-tag :type="scope.row.type === 'allow' ? 'success' : 'danger'">
                {{ scope.row.type.toUpperCase() }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="comment" label="Comment" />
          <el-table-column prop="created_at" label="Created At">
             <template #default="scope">
                {{ new Date(scope.row.created_at).toLocaleString() }}
            </template>
          </el-table-column>
          <el-table-column label="Actions" width="120">
            <template #default="scope">
              <el-button type="danger" size="small" @click="deleteIPRule(scope.row.id)">Delete</el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-tab-pane>

      <!-- Sensitive Words Tab -->
      <el-tab-pane label="Sensitive Words Monitoring" name="words">
        <div class="tab-actions">
          <el-button type="primary" @click="wordDialogVisible = true">Add Sensitive Word</el-button>
        </div>
         <el-alert
            title="Monitoring rules: One rule per row. Supports plain text or regex."
            type="info"
            show-icon
            style="margin-bottom: 20px;"
          />
        <el-table :data="sensitiveWords" style="width: 100%">
          <el-table-column prop="word" label="Pattern / Word" />
          <el-table-column prop="is_regex" label="Is Regex" width="100">
            <template #default="scope">
              <el-tag :type="scope.row.is_regex ? 'warning' : 'info'">{{ scope.row.is_regex ? 'Yes' : 'No' }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="created_at" label="Created At" width="200">
             <template #default="scope">
                {{ new Date(scope.row.created_at).toLocaleString() }}
            </template>
          </el-table-column>
          <el-table-column label="Actions" width="120">
            <template #default="scope">
              <el-button type="danger" size="small" @click="deleteSensitiveWord(scope.row.id)">Delete</el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-tab-pane>
    </el-tabs>

    <!-- IP Rule Dialog -->
    <el-dialog v-model="ipDialogVisible" title="Add IP Rule" width="400px">
      <el-form :model="ipForm" label-width="80px">
        <el-form-item label="IP">
          <el-input v-model="ipForm.ip" placeholder="e.g. 192.168.1.1" />
        </el-form-item>
        <el-form-item label="Type">
          <el-select v-model="ipForm.type">
            <el-option label="Allow (Whitelist)" value="allow" />
            <el-option label="Block (Blacklist)" value="block" />
          </el-select>
        </el-form-item>
        <el-form-item label="Comment">
          <el-input v-model="ipForm.comment" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="ipDialogVisible = false">Cancel</el-button>
        <el-button type="primary" @click="createIPRule">Add</el-button>
      </template>
    </el-dialog>

    <!-- Sensitive Word Dialog -->
    <el-dialog v-model="wordDialogVisible" title="Add Sensitive Word" width="500px">
      <el-form :model="wordForm" label-width="100px">
        <el-form-item label="Pattern">
          <el-input v-model="wordForm.word" placeholder="Word or Regex Pattern" />
        </el-form-item>
        <el-form-item label="Is Regex">
          <el-switch v-model="wordForm.is_regex" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="wordDialogVisible = false">Cancel</el-button>
        <el-button type="primary" @click="createSensitiveWord">Add</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, reactive } from 'vue'
import { ElMessage } from 'element-plus'
import api from '../api'

const activeTab = ref('ip')
const ipRules = ref([])
const sensitiveWords = ref([])

const ipDialogVisible = ref(false)
const wordDialogVisible = ref(false)

const ipForm = reactive({
  ip: '',
  type: 'block',
  comment: ''
})

const wordForm = reactive({
  word: '',
  is_regex: false
})

const fetchIPRules = async () => {
  const res = await api.get('/security/ip-rules')
  ipRules.value = res.data
}

const fetchSensitiveWords = async () => {
  const res = await api.get('/security/sensitive-words')
  sensitiveWords.value = res.data
}

const createIPRule = async () => {
  if (!ipForm.ip) return
  try {
    await api.post('/security/ip-rules', ipForm)
    ElMessage.success('IP Rule added')
    ipDialogVisible.value = false
    ipForm.ip = ''
    ipForm.comment = ''
    fetchIPRules()
  } catch (e: any) {
    ElMessage.error(e.response?.data?.detail || 'Failed to add rule')
  }
}

const deleteIPRule = async (id: number) => {
  if (!confirm('Are you sure?')) return
  try {
    await api.delete(`/security/ip-rules/${id}`)
    ElMessage.success('Rule deleted')
    fetchIPRules()
  } catch (e) {
    ElMessage.error('Failed to delete rule')
  }
}

const createSensitiveWord = async () => {
  if (!wordForm.word) return
  try {
    await api.post('/security/sensitive-words', wordForm)
    ElMessage.success('Sensitive word added')
    wordDialogVisible.value = false
    wordForm.word = ''
    fetchSensitiveWords()
  } catch (e: any) {
    ElMessage.error(e.response?.data?.detail || 'Failed to add word')
  }
}

const deleteSensitiveWord = async (id: number) => {
  if (!confirm('Are you sure?')) return
  try {
    await api.delete(`/security/sensitive-words/${id}`)
    ElMessage.success('Word deleted')
    fetchSensitiveWords()
  } catch (e) {
    ElMessage.error('Failed to delete word')
  }
}

onMounted(() => {
  fetchIPRules()
  fetchSensitiveWords()
})
</script>

<style scoped>
.page-header {
  margin-bottom: 20px;
}
.tab-actions {
  margin-bottom: 15px;
}
</style>
