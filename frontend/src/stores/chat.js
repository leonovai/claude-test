/**
 * Pinia store for managing chat sessions and messages.
 */
import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import * as api from '@/services/api'

export const useChatStore = defineStore('chat', () => {
  // State
  const sessions = ref([])
  const currentSession = ref(null)
  const messages = ref([])
  const loading = ref(false)
  const sendingMessage = ref(false)
  const error = ref(null)

  // Getters
  const hasSessions = computed(() => sessions.value.length > 0)
  const currentSessionId = computed(() => currentSession.value?.id)
  const activeSessions = computed(() =>
    sessions.value.filter(s => s.is_active)
  )

  // Actions
  const loadSessions = async (paperId) => {
    loading.value = true
    error.value = null
    try {
      sessions.value = await api.getPaperSessions(paperId)
      // If there are sessions but no current session, set the first one
      if (sessions.value.length > 0 && !currentSession.value) {
        await setCurrentSession(sessions.value[0])
      }
    } catch (err) {
      error.value = err.message
      console.error('Error loading sessions:', err)
    } finally {
      loading.value = false
    }
  }

  const createSession = async (paperId, title = 'New Chat') => {
    loading.value = true
    error.value = null
    try {
      const newSession = await api.createChatSession(paperId, title)
      sessions.value.push(newSession)
      await setCurrentSession(newSession)
      return newSession
    } catch (err) {
      error.value = err.message
      console.error('Error creating session:', err)
      throw err
    } finally {
      loading.value = false
    }
  }

  const setCurrentSession = async (session) => {
    currentSession.value = session
    await loadMessages(session.id)
  }

  const updateSession = async (sessionId, updates) => {
    loading.value = true
    error.value = null
    try {
      const updated = await api.updateChatSession(sessionId, updates)
      const index = sessions.value.findIndex(s => s.id === sessionId)
      if (index !== -1) {
        sessions.value[index] = updated
      }
      if (currentSession.value?.id === sessionId) {
        currentSession.value = updated
      }
      return updated
    } catch (err) {
      error.value = err.message
      console.error('Error updating session:', err)
      throw err
    } finally {
      loading.value = false
    }
  }

  const deleteSession = async (sessionId) => {
    loading.value = true
    error.value = null
    try {
      await api.deleteChatSession(sessionId)
      sessions.value = sessions.value.filter(s => s.id !== sessionId)
      if (currentSession.value?.id === sessionId) {
        currentSession.value = sessions.value[0] || null
        if (currentSession.value) {
          await loadMessages(currentSession.value.id)
        } else {
          messages.value = []
        }
      }
    } catch (err) {
      error.value = err.message
      console.error('Error deleting session:', err)
      throw err
    } finally {
      loading.value = false
    }
  }

  const loadMessages = async (sessionId) => {
    loading.value = true
    error.value = null
    try {
      messages.value = await api.getSessionMessages(sessionId)
    } catch (err) {
      error.value = err.message
      console.error('Error loading messages:', err)
    } finally {
      loading.value = false
    }
  }

  const sendMessage = async (message, includeAnnotations = true) => {
    if (!currentSession.value) {
      throw new Error('No active chat session')
    }

    sendingMessage.value = true
    error.value = null
    try {
      const result = await api.sendMessage(
        currentSession.value.id,
        message,
        includeAnnotations
      )

      // Add both user message and AI response to messages
      messages.value.push(result.message)
      messages.value.push(result.response)

      return result
    } catch (err) {
      error.value = err.message
      console.error('Error sending message:', err)
      throw err
    } finally {
      sendingMessage.value = false
    }
  }

  const clearMessages = () => {
    messages.value = []
  }

  const clearSessions = () => {
    sessions.value = []
    currentSession.value = null
    messages.value = []
  }

  const clearError = () => {
    error.value = null
  }

  return {
    // State
    sessions,
    currentSession,
    messages,
    loading,
    sendingMessage,
    error,
    // Getters
    hasSessions,
    currentSessionId,
    activeSessions,
    // Actions
    loadSessions,
    createSession,
    setCurrentSession,
    updateSession,
    deleteSession,
    loadMessages,
    sendMessage,
    clearMessages,
    clearSessions,
    clearError,
  }
})
