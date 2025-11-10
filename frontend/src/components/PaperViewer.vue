<template>
  <div class="h-full flex flex-col">
    <!-- Toolbar -->
    <div class="flex-shrink-0 bg-gray-50 border-b border-gray-200 px-4 py-2 flex items-center justify-between">
      <div class="flex items-center space-x-2">
        <button
          @click="createHighlight"
          :disabled="!hasSelection"
          class="px-3 py-1 text-sm font-medium rounded-md transition-colors"
          :class="
            hasSelection
              ? 'bg-yellow-100 text-yellow-800 hover:bg-yellow-200'
              : 'bg-gray-100 text-gray-400 cursor-not-allowed'
          "
          title="Highlight selected text"
        >
          🖍️ Highlight
        </button>
        <button
          @click="createNote"
          :disabled="!hasSelection"
          class="px-3 py-1 text-sm font-medium rounded-md transition-colors"
          :class="
            hasSelection
              ? 'bg-blue-100 text-blue-800 hover:bg-blue-200'
              : 'bg-gray-100 text-gray-400 cursor-not-allowed'
          "
          title="Add note to selected text"
        >
          📝 Note
        </button>
      </div>

      <div class="text-sm text-gray-600">
        {{ annotationStore.annotations.length }} annotations
      </div>
    </div>

    <!-- Paper Content -->
    <div
      ref="contentArea"
      class="flex-1 overflow-y-auto scrollbar-thin px-8 py-6"
      @mouseup="handleTextSelection"
    >
      <div class="max-w-4xl mx-auto">
        <!-- Abstract (if available) -->
        <div v-if="paperStore.currentPaper?.abstract" class="mb-8 p-6 bg-blue-50 rounded-lg border border-blue-200">
          <h2 class="text-lg font-semibold text-gray-900 mb-2">Abstract</h2>
          <p class="text-gray-700 leading-relaxed">
            {{ paperStore.currentPaper.abstract }}
          </p>
        </div>

        <!-- Main Content -->
        <div
          class="prose prose-sm max-w-none markdown-content"
          v-html="renderedContent"
        ></div>

        <!-- Annotations Overlay -->
        <div
          v-for="annotation in annotationStore.annotations"
          :key="annotation.id"
          class="annotation-marker"
          :data-annotation-id="annotation.id"
        ></div>
      </div>
    </div>

    <!-- Note Creation Modal -->
    <div
      v-if="showNoteModal"
      class="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50"
      @click.self="closeNoteModal"
    >
      <div class="bg-white rounded-lg shadow-xl p-6 w-full max-w-md">
        <h3 class="text-lg font-semibold text-gray-900 mb-4">Add Note</h3>
        <div class="mb-4">
          <label class="block text-sm font-medium text-gray-700 mb-2">
            Selected Text:
          </label>
          <p class="text-sm text-gray-600 bg-gray-50 p-2 rounded border border-gray-200">
            "{{ selectedText }}"
          </p>
        </div>
        <div class="mb-4">
          <label class="block text-sm font-medium text-gray-700 mb-2">
            Your Note:
          </label>
          <textarea
            v-model="noteContent"
            class="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-primary-500"
            rows="4"
            placeholder="Enter your note here..."
          ></textarea>
        </div>
        <div class="flex justify-end space-x-3">
          <button
            @click="closeNoteModal"
            class="px-4 py-2 text-sm font-medium text-gray-700 bg-gray-100 rounded-md hover:bg-gray-200"
          >
            Cancel
          </button>
          <button
            @click="saveNote"
            class="px-4 py-2 text-sm font-medium text-white bg-primary-600 rounded-md hover:bg-primary-700"
          >
            Save Note
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { usePaperStore } from '@/stores/paper'
import { useAnnotationStore } from '@/stores/annotation'
import MarkdownIt from 'markdown-it'

const paperStore = usePaperStore()
const annotationStore = useAnnotationStore()

const contentArea = ref(null)
const selectedText = ref('')
const hasSelection = ref(false)
const showNoteModal = ref(false)
const noteContent = ref('')

// Markdown renderer
const md = new MarkdownIt({
  html: true,
  linkify: true,
  typographer: true,
})

const renderedContent = computed(() => {
  if (!paperStore.currentPaper?.content) return ''
  return md.render(paperStore.currentPaper.content)
})

const handleTextSelection = () => {
  const selection = window.getSelection()
  const text = selection.toString().trim()

  if (text.length > 0) {
    selectedText.value = text
    hasSelection.value = true
  } else {
    selectedText.value = ''
    hasSelection.value = false
  }
}

const createHighlight = async () => {
  if (!selectedText.value || !paperStore.currentPaper) return

  try {
    await annotationStore.createAnnotation({
      paper_id: paperStore.currentPaper.id,
      type: 'highlight',
      selected_text: selectedText.value,
      color: '#FFFF00',
    })

    // Clear selection
    window.getSelection().removeAllRanges()
    selectedText.value = ''
    hasSelection.value = false
  } catch (error) {
    console.error('Failed to create highlight:', error)
    alert('Failed to create highlight')
  }
}

const createNote = () => {
  if (!selectedText.value) return
  showNoteModal.value = true
}

const closeNoteModal = () => {
  showNoteModal.value = false
  noteContent.value = ''
}

const saveNote = async () => {
  if (!selectedText.value || !paperStore.currentPaper) return

  try {
    await annotationStore.createAnnotation({
      paper_id: paperStore.currentPaper.id,
      type: 'note',
      selected_text: selectedText.value,
      note_content: noteContent.value,
      color: '#ADD8E6',
    })

    // Clear selection and close modal
    window.getSelection().removeAllRanges()
    closeNoteModal()
    selectedText.value = ''
    hasSelection.value = false
  } catch (error) {
    console.error('Failed to create note:', error)
    alert('Failed to create note')
  }
}
</script>

<style scoped>
.prose {
  color: #1f2937;
}

.prose :deep(h1) {
  font-size: 2em;
  font-weight: 700;
  margin-top: 1.5em;
  margin-bottom: 0.5em;
}

.prose :deep(h2) {
  font-size: 1.5em;
  font-weight: 600;
  margin-top: 1.25em;
  margin-bottom: 0.5em;
}

.prose :deep(h3) {
  font-size: 1.25em;
  font-weight: 600;
  margin-top: 1em;
  margin-bottom: 0.5em;
}

.prose :deep(p) {
  margin-bottom: 1em;
  line-height: 1.75;
}

.prose :deep(ul),
.prose :deep(ol) {
  margin-left: 1.5em;
  margin-bottom: 1em;
}

.prose :deep(li) {
  margin-bottom: 0.5em;
}

.prose :deep(code) {
  background-color: #f3f4f6;
  padding: 0.2em 0.4em;
  border-radius: 0.25em;
  font-size: 0.9em;
}

.prose :deep(pre) {
  background-color: #1f2937;
  color: #f3f4f6;
  padding: 1em;
  border-radius: 0.5em;
  overflow-x: auto;
  margin-bottom: 1em;
}

.prose :deep(pre code) {
  background-color: transparent;
  padding: 0;
}

.prose :deep(blockquote) {
  border-left: 4px solid #d1d5db;
  padding-left: 1em;
  font-style: italic;
  margin: 1em 0;
}

.prose :deep(a) {
  color: #0ea5e9;
  text-decoration: underline;
}

.prose :deep(a:hover) {
  color: #0284c7;
}
</style>
