/**
 * Pinia store for managing annotations.
 */
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import * as api from '@/services/api'

export const useAnnotationStore = defineStore('annotation', () => {
  // State
  const annotations = ref([])
  const loading = ref(false)
  const error = ref(null)

  // Getters
  const highlights = computed(() =>
    annotations.value.filter(a => a.type === 'highlight')
  )

  const notes = computed(() =>
    annotations.value.filter(a => a.type === 'note')
  )

  const bookmarks = computed(() =>
    annotations.value.filter(a => a.type === 'bookmark')
  )

  // Actions
  const loadAnnotations = async (paperId) => {
    loading.value = true
    error.value = null
    try {
      annotations.value = await api.getPaperAnnotations(paperId)
    } catch (err) {
      error.value = err.message
      console.error('Error loading annotations:', err)
    } finally {
      loading.value = false
    }
  }

  const createAnnotation = async (annotationData) => {
    loading.value = true
    error.value = null
    try {
      const newAnnotation = await api.createAnnotation(annotationData)
      annotations.value.push(newAnnotation)
      return newAnnotation
    } catch (err) {
      error.value = err.message
      console.error('Error creating annotation:', err)
      throw err
    } finally {
      loading.value = false
    }
  }

  const updateAnnotation = async (annotationId, updates) => {
    loading.value = true
    error.value = null
    try {
      const updated = await api.updateAnnotation(annotationId, updates)
      const index = annotations.value.findIndex(a => a.id === annotationId)
      if (index !== -1) {
        annotations.value[index] = updated
      }
      return updated
    } catch (err) {
      error.value = err.message
      console.error('Error updating annotation:', err)
      throw err
    } finally {
      loading.value = false
    }
  }

  const deleteAnnotation = async (annotationId) => {
    loading.value = true
    error.value = null
    try {
      await api.deleteAnnotation(annotationId)
      annotations.value = annotations.value.filter(a => a.id !== annotationId)
    } catch (err) {
      error.value = err.message
      console.error('Error deleting annotation:', err)
      throw err
    } finally {
      loading.value = false
    }
  }

  const clearAnnotations = () => {
    annotations.value = []
  }

  const clearError = () => {
    error.value = null
  }

  return {
    // State
    annotations,
    loading,
    error,
    // Getters
    highlights,
    notes,
    bookmarks,
    // Actions
    loadAnnotations,
    createAnnotation,
    updateAnnotation,
    deleteAnnotation,
    clearAnnotations,
    clearError,
  }
})
