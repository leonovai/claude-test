<template>
  <div class="h-full flex flex-col">
    <!-- Chat Tabs -->
    <div class="flex-shrink-0 bg-gray-50 border-b border-gray-200">
      <div class="flex items-center overflow-x-auto scrollbar-thin">
        <div
          v-for="session in chatStore.sessions"
          :key="session.id"
          class="flex items-center border-r border-gray-200 group"
        >
          <button
            @click="switchSession(session)"
            class="px-4 py-3 text-sm font-medium transition-colors whitespace-nowrap"
            :class="
              chatStore.currentSessionId === session.id
                ? 'bg-white text-primary-600 border-b-2 border-primary-600'
                : 'text-gray-600 hover:text-gray-900 hover:bg-gray-100'
            "
          >
            {{ session.title }}
          </button>
          <button
            v-if="chatStore.sessions.length > 1"
            @click="deleteSession(session.id)"
            class="px-2 py-3 text-gray-400 hover:text-red-600 opacity-0 group-hover:opacity-100 transition-opacity"
            title="Close tab"
          >
            <svg class="h-4 w-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path
                stroke-linecap="round"
                stroke-linejoin="round"
                stroke-width="2"
                d="M6 18L18 6M6 6l12 12"
              />
            </svg>
          </button>
        </div>

        <!-- New Tab Button -->
        <button
          @click="createNewSession"
          class="px-4 py-3 text-sm font-medium text-gray-600 hover:text-gray-900 hover:bg-gray-100 transition-colors flex-shrink-0"
          title="New chat"
        >
          <svg class="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path
              stroke-linecap="round"
              stroke-linejoin="round"
              stroke-width="2"
              d="M12 4v16m8-8H4"
            />
          </svg>
        </button>
      </div>
    </div>

    <!-- Messages Area -->
    <div ref="messagesContainer" class="flex-1 overflow-y-auto scrollbar-thin p-4 space-y-4">
      <div v-if="chatStore.loading && !chatStore.messages.length" class="text-center py-8">
        <div class="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600 mx-auto"></div>
        <p class="mt-4 text-sm text-gray-600">Loading messages...</p>
      </div>

      <div
        v-else-if="!chatStore.messages.length"
        class="text-center py-12 text-gray-500"
      >
        <svg
          class="mx-auto h-12 w-12 text-gray-400"
          fill="none"
          stroke="currentColor"
          viewBox="0 0 24 24"
        >
          <path
            stroke-linecap="round"
            stroke-linejoin="round"
            stroke-width="2"
            d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z"
          />
        </svg>
        <p class="mt-4">No messages yet. Start a conversation about this paper!</p>
      </div>

      <div v-else>
        <div
          v-for="message in chatStore.messages"
          :key="message.id"
          class="flex"
          :class="message.role === 'user' ? 'justify-end' : 'justify-start'"
        >
          <div
            class="max-w-[85%] rounded-lg px-4 py-3"
            :class="
              message.role === 'user'
                ? 'bg-primary-600 text-white'
                : 'bg-gray-100 text-gray-900'
            "
          >
            <div
              v-if="message.role === 'assistant'"
              class="markdown-content"
              v-html="renderMarkdown(message.content)"
            ></div>
            <div v-else>{{ message.content }}</div>
            <div
              class="text-xs mt-1 opacity-70"
            >
              {{ formatTime(message.created_at) }}
            </div>
          </div>
        </div>

        <!-- Typing indicator -->
        <div v-if="chatStore.sendingMessage" class="flex justify-start">
          <div class="bg-gray-100 rounded-lg px-4 py-3">
            <div class="flex space-x-2">
              <div class="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
              <div class="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style="animation-delay: 0.2s"></div>
              <div class="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style="animation-delay: 0.4s"></div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Input Area -->
    <div class="flex-shrink-0 bg-white border-t border-gray-200 p-4">
      <form @submit.prevent="sendMessage" class="flex space-x-3">
        <input
          v-model="messageInput"
          type="text"
          placeholder="Ask a question about this paper..."
          class="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent"
          :disabled="chatStore.sendingMessage"
        />
        <button
          type="submit"
          :disabled="!messageInput.trim() || chatStore.sendingMessage"
          class="px-6 py-2 bg-primary-600 text-white rounded-lg font-medium transition-colors disabled:opacity-50 disabled:cursor-not-allowed hover:bg-primary-700"
        >
          <span v-if="!chatStore.sendingMessage">Send</span>
          <span v-else>Sending...</span>
        </button>
      </form>

      <!-- Options -->
      <div class="mt-2 flex items-center text-sm">
        <label class="flex items-center text-gray-600 cursor-pointer">
          <input
            v-model="includeAnnotations"
            type="checkbox"
            class="mr-2 rounded"
          />
          Include annotations in context
        </label>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, nextTick, watch, onMounted } from 'vue'
import { useChatStore } from '@/stores/chat'
import MarkdownIt from 'markdown-it'
import hljs from 'highlight.js/lib/common'
import 'highlight.js/styles/github-dark.css'

const props = defineProps({
  paperId: {
    type: String,
    required: true,
  },
})

const chatStore = useChatStore()
const messageInput = ref('')
const includeAnnotations = ref(true)
const messagesContainer = ref(null)

// Markdown renderer with syntax highlighting
const md = new MarkdownIt({
  html: true,
  linkify: true,
  typographer: true,
  highlight: (str, lang) => {
    if (lang && hljs.getLanguage(lang)) {
      try {
        return hljs.highlight(str, { language: lang }).value
      } catch (err) {
        console.error(err)
      }
    }
    return ''
  },
})

const renderMarkdown = (content) => {
  return md.render(content)
}

const sendMessage = async () => {
  if (!messageInput.value.trim() || chatStore.sendingMessage) return

  const message = messageInput.value
  messageInput.value = ''

  try {
    await chatStore.sendMessage(message, includeAnnotations.value)
    await scrollToBottom()
  } catch (error) {
    console.error('Failed to send message:', error)
    // Restore message on error
    messageInput.value = message
    alert('Failed to send message. Please try again.')
  }
}

const switchSession = async (session) => {
  await chatStore.setCurrentSession(session)
}

const createNewSession = async () => {
  try {
    await chatStore.createSession(props.paperId, 'New Chat')
  } catch (error) {
    console.error('Failed to create session:', error)
  }
}

const deleteSession = async (sessionId) => {
  if (confirm('Delete this chat?')) {
    try {
      await chatStore.deleteSession(sessionId)
    } catch (error) {
      console.error('Failed to delete session:', error)
    }
  }
}

const scrollToBottom = async () => {
  await nextTick()
  if (messagesContainer.value) {
    messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
  }
}

const formatTime = (timestamp) => {
  const date = new Date(timestamp)
  return date.toLocaleTimeString('en-US', {
    hour: '2-digit',
    minute: '2-digit',
  })
}

// Watch for new messages and scroll to bottom
watch(
  () => chatStore.messages.length,
  () => {
    scrollToBottom()
  }
)

// Scroll to bottom on mount
onMounted(() => {
  scrollToBottom()
})
</script>

<style scoped>
.markdown-content :deep(p) {
  margin-bottom: 0.75em;
}

.markdown-content :deep(p:last-child) {
  margin-bottom: 0;
}

.markdown-content :deep(ul),
.markdown-content :deep(ol) {
  margin-left: 1.25em;
  margin-bottom: 0.75em;
}

.markdown-content :deep(li) {
  margin-bottom: 0.25em;
}

.markdown-content :deep(code) {
  background-color: rgba(0, 0, 0, 0.1);
  padding: 0.1em 0.3em;
  border-radius: 0.2em;
  font-size: 0.9em;
}

.markdown-content :deep(pre) {
  background-color: #1f2937;
  padding: 1em;
  border-radius: 0.5em;
  overflow-x: auto;
  margin: 0.75em 0;
}

.markdown-content :deep(pre code) {
  background-color: transparent;
  padding: 0;
  color: #f3f4f6;
}

.markdown-content :deep(h1),
.markdown-content :deep(h2),
.markdown-content :deep(h3) {
  font-weight: 600;
  margin-top: 1em;
  margin-bottom: 0.5em;
}

.markdown-content :deep(h1) {
  font-size: 1.5em;
}

.markdown-content :deep(h2) {
  font-size: 1.25em;
}

.markdown-content :deep(h3) {
  font-size: 1.1em;
}

.markdown-content :deep(blockquote) {
  border-left: 3px solid rgba(0, 0, 0, 0.2);
  padding-left: 1em;
  margin: 0.75em 0;
  font-style: italic;
}
</style>
