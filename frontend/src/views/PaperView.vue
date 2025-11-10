<template>
  <div class="h-screen flex flex-col bg-gray-50">
    <!-- Header -->
    <header class="bg-white shadow-sm border-b border-gray-200 flex-shrink-0">
      <div class="px-4 py-3 flex items-center justify-between">
        <div class="flex items-center space-x-4">
          <button
            @click="goHome"
            class="text-gray-600 hover:text-gray-900 transition-colors"
            title="Back to home"
          >
            <svg class="h-6 w-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path
                stroke-linecap="round"
                stroke-linejoin="round"
                stroke-width="2"
                d="M10 19l-7-7m0 0l7-7m-7 7h18"
              />
            </svg>
          </button>
          <div>
            <h1 class="text-lg font-semibold text-gray-900">
              {{ paperStore.currentPaper?.title || paperStore.currentPaper?.filename || 'Loading...' }}
            </h1>
            <p v-if="paperStore.currentPaper?.authors" class="text-sm text-gray-600">
              {{ paperStore.currentPaper.authors }}
            </p>
          </div>
        </div>
      </div>
    </header>

    <!-- Two-Column Layout -->
    <div class="flex-1 flex overflow-hidden">
      <!-- Left Column: Paper Viewer -->
      <div class="flex-1 overflow-hidden border-r border-gray-200 bg-white">
        <PaperViewer v-if="paperStore.currentPaper" />
        <div v-else class="h-full flex items-center justify-center">
          <div class="text-center">
            <div class="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
            <p class="mt-4 text-sm text-gray-600">Loading paper...</p>
          </div>
        </div>
      </div>

      <!-- Right Column: Chat Interface -->
      <div class="w-1/2 overflow-hidden bg-white">
        <ChatInterface v-if="paperStore.currentPaper" :paper-id="paperStore.currentPaper.id" />
      </div>
    </div>
  </div>
</template>

<script setup>
import { onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { usePaperStore } from '@/stores/paper'
import { useAnnotationStore } from '@/stores/annotation'
import { useChatStore } from '@/stores/chat'
import PaperViewer from '@/components/PaperViewer.vue'
import ChatInterface from '@/components/ChatInterface.vue'

const props = defineProps({
  id: {
    type: String,
    required: true,
  },
})

const router = useRouter()
const paperStore = usePaperStore()
const annotationStore = useAnnotationStore()
const chatStore = useChatStore()

onMounted(async () => {
  // Load paper
  await paperStore.loadPaper(props.id)

  // Load annotations
  if (paperStore.currentPaper) {
    await annotationStore.loadAnnotations(props.id)
    await chatStore.loadSessions(props.id)

    // Create a default session if none exist
    if (!chatStore.hasSessions) {
      await chatStore.createSession(props.id, 'General Discussion')
    }
  }
})

// Watch for paper changes
watch(
  () => props.id,
  async (newId) => {
    await paperStore.loadPaper(newId)
    await annotationStore.loadAnnotations(newId)
    await chatStore.loadSessions(newId)
  }
)

const goHome = () => {
  router.push('/')
}
</script>
