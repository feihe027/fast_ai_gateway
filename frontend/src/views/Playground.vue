<template>
  <div class="playground-container">
    <div class="sidebar">
      <h3>Configuration</h3>
      <el-form label-position="top">
        <el-form-item label="API Key">
          <el-select v-model="selectedKey" placeholder="Select Key" style="width: 100%" @change="handleKeyChange">
            <el-option
              v-for="key in keys"
              :key="key.key"
              :label="key.name"
              :value="key.key"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="Model">
           <el-input v-model="model" placeholder="gpt-3.5-turbo" />
        </el-form-item>
        <el-form-item label="System Prompt">
          <el-input v-model="systemPrompt" type="textarea" :rows="3" />
        </el-form-item>
        <el-divider />
        <el-form-item label="Temperature">
           <el-slider v-model="temperature" :min="0" :max="2" :step="0.1" />
        </el-form-item>
        <el-button @click="clearMessages" style="width: 100%" type="danger" plain>New Chat</el-button>
      </el-form>
    </div>
    
    <div class="chat-area">
      <div class="messages" ref="messagesRef">
        <div v-for="(msg, index) in messages" :key="index" :class="['message', msg.role]">
          <div class="message-role">{{ msg.role }}</div>
          <div v-if="msg.role === 'assistant'" class="message-content markdown-body" v-html="renderMarkdown(msg.content)"></div>
          <div v-else class="message-content">{{ msg.content }}</div>
        </div>
      </div>
      
      <div class="input-area">
        <el-input
          v-model="input"
          type="textarea"
          :rows="3"
          placeholder="Type your message..."
          @keydown.enter.ctrl="sendMessage"
        />
        <el-button type="primary" :loading="loading" @click="sendMessage" style="margin-left: 10px; height: 100%">
          Send
        </el-button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import api from '../api'
import axios from 'axios'
import MarkdownIt from 'markdown-it'
import hljs from 'highlight.js'
import 'highlight.js/styles/github.css' 

// Custom logic for copy button in code blocks
const md = new MarkdownIt({
  html: false,
  linkify: true,
  typographer: true,
});

md.set({
  highlight: (str: string, lang?: string): string => {
    const language = lang || 'text'
    const validLang = !!(lang && hljs.getLanguage(lang))

    try {
      const highlighted: string = validLang
        ? hljs.highlight(str, { language, ignoreIllegals: true }).value
        : md.utils.escapeHtml(str)

      return `<div class="code-block-wrapper"><div class="code-block-header"><span class="code-lang">${language}</span><button class="copy-btn" onclick="copyCode(this)">Copy</button></div><pre class="hljs"><code>${highlighted}</code></pre><textarea class="code-raw" style="display:none;">${md.utils.escapeHtml(str)}</textarea></div>`
    } catch (_) {
      return '<pre class="hljs"><code>' + md.utils.escapeHtml(str) + '</code></pre>'
    }
  },
});

// Global function for copy button interaction (since HTML is injected)
(window as any).copyCode = (btn: HTMLElement) => {
    const wrapper = btn.closest('.code-block-wrapper');
    if (!wrapper) return;
    
    const textarea = wrapper.querySelector('.code-raw') as HTMLTextAreaElement;
    if (!textarea) return;
    
    const text = textarea.value.replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&').replace(/&quot;/g, '"').replace(/&#39;/g, "'");
    
    navigator.clipboard.writeText(text).then(() => {
        const originalText = btn.innerText;
        btn.innerText = 'Copied!';
        setTimeout(() => {
            btn.innerText = originalText;
        }, 2000);
    }).catch(err => {
        console.error('Failed to copy: ', err);
    });
};

const renderMarkdown = (text: string) => {
    return md.render(text)
}

type GatewayKey = {
  key: string
  name: string
  allowed_models?: string[] | null
}

const keys = ref<GatewayKey[]>([])
const selectedKey = ref('')
const model = ref('gpt-3.5-turbo')
const systemPrompt = ref('You are a helpful assistant.')
const temperature = ref(0.7)

const messages = ref<{role: string, content: string}[]>([])
const input = ref('')
const loading = ref(false)
const messagesRef = ref<HTMLDivElement | null>(null)

const fetchKeys = async () => {
  const res = await api.get('/keys')
  keys.value = res.data
  if (keys.value.length > 0) {
    selectedKey.value = keys.value[0].key
    
    // Auto-select first allowed model if available
    const keyObj = keys.value[0]
    if (keyObj.allowed_models && keyObj.allowed_models.length > 0) {
      model.value = keyObj.allowed_models[0]
    }
  }
}

const handleKeyChange = (val: string) => {
    const keyObj = keys.value.find((k: any) => k.key === val)
    if (keyObj && keyObj.allowed_models && keyObj.allowed_models.length > 0) {
        model.value = keyObj.allowed_models[0]
    }
}

const scrollToBottom = () => {
    nextTick(() => {
        const el = messagesRef.value
        if (!el) return
        el.scrollTop = el.scrollHeight
    })
}

const clearMessages = () => {
  messages.value = []
  input.value = ''
  ElMessage.info('Chat history cleared')
}

const sendMessage = async () => {
  if (!input.value.trim()) return
  if (!selectedKey.value) {
    ElMessage.error('Please select an API Key first')
    return
  }

  const userMsg = input.value
  messages.value.push({ role: 'user', content: userMsg })
  input.value = ''
  loading.value = true
  scrollToBottom()

  try {
    // Construct full messages with system prompt
    const fullMessages = [
        { role: 'system', content: systemPrompt.value },
        ...messages.value
    ]

    // Call the gateway directly
    const res = await axios.post('http://localhost:8000/v1/chat/completions', {
        model: model.value,
        messages: fullMessages,
        temperature: temperature.value
    }, {
        headers: {
            'Authorization': `Bearer ${selectedKey.value}`,
            'Content-Type': 'application/json'
        }
    })

    const assistantMsg = res.data.choices[0].message.content
    messages.value.push({ role: 'assistant', content: assistantMsg })
  } catch (e: any) {
    console.error(e)
    messages.value.push({ role: 'system', content: `Error: ${e.response?.data?.detail || e.message}` })
  } finally {
    loading.value = false
    scrollToBottom()
  }
}

onMounted(fetchKeys)
</script>

<style scoped>
.playground-container {
  display: flex;
  height: calc(100vh - 100px); /* Adjust based on header/padding */
  background: #fff;
  border-radius: 4px;
  box-shadow: 0 2px 12px 0 rgba(0,0,0,0.1);
  overflow: hidden;
}

.sidebar {
  width: 300px;
  padding: 20px;
  border-right: 1px solid #dcdfe6;
  background-color: #f9fafc;
  overflow-y: auto;
}

.chat-area {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.messages {
  flex: 1;
  padding: 20px;
  overflow-y: auto;
  background-color: #fff;
}

.message {
  margin-bottom: 20px;
  max-width: 80%;
}

.message.user {
  margin-left: auto;
  background-color: #e8f5e9;
  padding: 10px;
  border-radius: 8px;
}

.message.assistant {
  margin-right: auto;
  background-color: #f4f4f5;
  padding: 10px;
  border-radius: 8px;
}

.message.system {
  width: 100%;
  text-align: center;
  color: #f56c6c;
  font-size: 12px;
}

.message-role {
  font-weight: bold;
  font-size: 12px;
  margin-bottom: 5px;
  color: #606266;
  text-transform: capitalize;
}

.input-area {
  padding: 20px;
  border-top: 1px solid #dcdfe6;
  display: flex;
  background-color: #fff;
}
</style>

<style>
/* Global Markdown Styles */
.markdown-body pre {
    margin: 0;
    padding: 0;
    background: transparent;
    border-radius: 0 0 6px 6px;
}

.code-block-wrapper {
    background-color: #282c34;
    border-radius: 6px;
    margin-bottom: 16px;
    overflow: hidden;
    display: flex;
    flex-direction: column;
}

.code-block-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 4px 12px;
    background-color: #21252b;
    color: #abb2bf;
    font-size: 12px;
    line-height: 1;
    border-bottom: 1px solid #181a1f;
    margin: 0;
    flex-shrink: 0;
}

.code-lang {
    font-weight: bold;
    text-transform: uppercase;
    margin: 0;
}

.copy-btn {
    background: transparent;
    border: none;
    color: #abb2bf;
    cursor: pointer;
    font-size: 12px;
    padding: 4px 8px;
    border-radius: 4px;
    transition: background 0.2s;
    display: flex;
    align-items: center;
    margin: 0;
}

.copy-btn:hover {
    background-color: rgba(255, 255, 255, 0.1);
    color: #fff;
}

.markdown-body pre.hljs {
    padding: 1em;
    overflow-x: auto;
    color: #abb2bf;
}

.markdown-body code {
    font-family: Consolas, Monaco, 'Andale Mono', 'Ubuntu Mono', monospace;
}
.markdown-body p {
    margin-bottom: 10px;
}
.markdown-body ul, .markdown-body ol {
    padding-left: 20px;
    margin-bottom: 10px;
}
</style>
