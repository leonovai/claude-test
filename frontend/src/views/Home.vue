<template>
  <div class="h-screen flex flex-col bg-gray-50">
    <!-- Header -->
    <header class="bg-white shadow-sm border-b border-gray-200">
      <div class="max-w-7xl mx-auto px-4 py-4 sm:px-6 lg:px-8">
        <h1 class="text-3xl font-bold text-gray-900">
          📚 Interactive Scientific Papers Reader
        </h1>
        <p class="mt-1 text-sm text-gray-600">
          Upload and analyze scientific papers with AI assistance
        </p>
      </div>
    </header>

    <!-- Main Content -->
    <main class="flex-1 overflow-auto">
      <div class="max-w-7xl mx-auto px-4 py-8 sm:px-6 lg:px-8">
        <!-- Upload Section -->
        <div class="mb-8">
          <div class="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <h2 class="text-xl font-semibold text-gray-900 mb-4">
              Upload a Paper
            </h2>

            <!-- Upload Area -->
            <div
              class="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center hover:border-primary-500 transition-colors cursor-pointer"
              :class="{ 'border-primary-500 bg-primary-50': isDragging }"
              @dragover.prevent="isDragging = true"
              @dragleave.prevent="isDragging = false"
              @drop.prevent="handleDrop"
              @click="triggerFileInput"
            >
              <input
                ref="fileInput"
                type="file"
                accept=".pdf"
                class="hidden"
                @change="handleFileSelect"
              />

              <div v-if="!paperStore.loading">
                <svg
                  class="mx-auto h-12 w-12 text-gray-400"
                  stroke="currentColor"
                  fill="none"
                  viewBox="0 0 48 48"
                >
                  <path
                    d="M28 8H12a4 4 0 00-4 4v20m32-12v8m0 0v8a4 4 0 01-4 4H12a4 4 0 01-4-4v-4m32-4l-3.172-3.172a4 4 0 00-5.656 0L28 28M8 32l9.172-9.172a4 4 0 015.656 0L28 28m0 0l4 4m4-24h8m-4-4v8m-12 4h.02"
                    stroke-width="2"
                    stroke-linecap="round"
                    stroke-linejoin="round"
                  />
                </svg>
                <p class="mt-2 text-sm text-gray-600">
                  <span class="font-semibold text-primary-600">Click to upload</span>
                  or drag and drop
                </p>
                <p class="mt-1 text-xs text-gray-500">PDF files only (max 50MB)</p>
              </div>

              <div v-else class="text-gray-600">
                <div class="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
                <p class="mt-4 text-sm">Processing paper...</p>
              </div>
            </div>

            <!-- Error Display -->
            <div
              v-if="paperStore.error"
              class="mt-4 p-4 bg-red-50 border border-red-200 rounded-lg"
            >
              <p class="text-sm text-red-800">{{ paperStore.error }}</p>
            </div>
          </div>
        </div>

        <!-- Papers List -->
        <div class="bg-white rounded-lg shadow-sm border border-gray-200">
          <div class="px-6 py-4 border-b border-gray-200">
            <h2 class="text-xl font-semibold text-gray-900">Your Papers</h2>
          </div>

          <div v-if="paperStore.loading && !paperStore.hasPapers" class="p-8 text-center">
            <div class="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
            <p class="mt-4 text-sm text-gray-600">Loading papers...</p>
          </div>

          <div v-else-if="!paperStore.hasPapers" class="p-8 text-center text-gray-500">
            <p>No papers uploaded yet. Upload your first paper above!</p>
          </div>

          <div v-else class="divide-y divide-gray-200">
            <div
              v-for="paper in paperStore.papers"
              :key="paper.id"
              class="p-6 hover:bg-gray-50 transition-colors cursor-pointer"
              @click="openPaper(paper.id)"
            >
              <div class="flex items-start justify-between">
                <div class="flex-1">
                  <h3 class="text-lg font-medium text-gray-900">
                    {{ paper.title || paper.filename }}
                  </h3>
                  <p class="mt-1 text-sm text-gray-500">
                    Uploaded {{ formatDate(paper.created_at) }}
                  </p>
                </div>
                <button
                  class="ml-4 text-gray-400 hover:text-red-600 transition-colors"
                  @click.stop="deletePaper(paper.id)"
                  title="Delete paper"
                >
                  <svg class="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path
                      stroke-linecap="round"
                      stroke-linejoin="round"
                      stroke-width="2"
                      d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"
                    />
                  </svg>
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { usePaperStore } from '@/stores/paper'

const router = useRouter()
const paperStore = usePaperStore()

const fileInput = ref(null)
const isDragging = ref(false)

onMounted(() => {
  paperStore.loadPapers()
})

const triggerFileInput = () => {
  fileInput.value.click()
}

const handleFileSelect = async (event) => {
  const file = event.target.files[0]
  if (file) {
    await uploadFile(file)
  }
}

const handleDrop = async (event) => {
  isDragging.value = false
  const file = event.dataTransfer.files[0]
  if (file && file.type === 'application/pdf') {
    await uploadFile(file)
  } else {
    alert('Please upload a PDF file')
  }
}

const uploadFile = async (file) => {
  try {
    const paper = await paperStore.uploadPaper(file)
    // Navigate to the paper view
    router.push(`/paper/${paper.id}`)
  } catch (error) {
    console.error('Upload failed:', error)
  }
}

const openPaper = (paperId) => {
  router.push(`/paper/${paperId}`)
}

const deletePaper = async (paperId) => {
  if (confirm('Are you sure you want to delete this paper?')) {
    try {
      await paperStore.deletePaper(paperId)
    } catch (error) {
      console.error('Delete failed:', error)
    }
  }
}

const formatDate = (dateString) => {
  const date = new Date(dateString)
  return date.toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
  })
}
</script>
