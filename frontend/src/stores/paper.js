/**
 * Pinia store for managing paper state.
 */
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import * as api from '@/services/api'

export const usePaperStore = defineStore('paper', () => {
  // State
  const papers = ref([])
  const currentPaper = ref(null)
  const loading = ref(false)
  const error = ref(null)

  // Getters
  const hasPapers = computed(() => papers.value.length > 0)
  const currentPaperId = computed(() => currentPaper.value?.id)

  // Actions
  const loadPapers = async () => {
    loading.value = true
    error.value = null
    try {
      papers.value = await api.getPapers()
    } catch (err) {
      error.value = err.message
      console.error('Error loading papers:', err)
    } finally {
      loading.value = false
    }
  }

  const loadPaper = async (paperId) => {
    loading.value = true
    error.value = null
    try {
      currentPaper.value = await api.getPaper(paperId)
    } catch (err) {
      error.value = err.message
      console.error('Error loading paper:', err)
    } finally {
      loading.value = false
    }
  }

  const uploadPaper = async (file) => {
    loading.value = true
    error.value = null
    try {
      const result = await api.uploadPaper(file)
      currentPaper.value = result.paper
      papers.value.unshift(result.paper)
      return result.paper
    } catch (err) {
      error.value = err.message
      console.error('Error uploading paper:', err)
      throw err
    } finally {
      loading.value = false
    }
  }

  const deletePaper = async (paperId) => {
    loading.value = true
    error.value = null
    try {
      await api.deletePaper(paperId)
      papers.value = papers.value.filter(p => p.id !== paperId)
      if (currentPaper.value?.id === paperId) {
        currentPaper.value = null
      }
    } catch (err) {
      error.value = err.message
      console.error('Error deleting paper:', err)
      throw err
    } finally {
      loading.value = false
    }
  }

  const setCurrentPaper = (paper) => {
    currentPaper.value = paper
  }

  const clearError = () => {
    error.value = null
  }

  return {
    // State
    papers,
    currentPaper,
    loading,
    error,
    // Getters
    hasPapers,
    currentPaperId,
    // Actions
    loadPapers,
    loadPaper,
    uploadPaper,
    deletePaper,
    setCurrentPaper,
    clearError,
  }
})
