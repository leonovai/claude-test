/**
 * API service for communicating with the backend.
 *
 * This module provides a clean interface for all API calls.
 */
import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api'

// Create axios instance with default config
const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// ===== Papers API =====

/**
 * Upload a PDF paper
 * @param {File} file - PDF file to upload
 * @returns {Promise} Paper data
 */
export const uploadPaper = async (file) => {
  const formData = new FormData()
  formData.append('file', file)

  const response = await apiClient.post('/papers/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  })
  return response.data
}

/**
 * Get list of all papers
 * @returns {Promise} Array of papers
 */
export const getPapers = async () => {
  const response = await apiClient.get('/papers')
  return response.data
}

/**
 * Get a specific paper by ID
 * @param {string} paperId - Paper ID
 * @returns {Promise} Paper data
 */
export const getPaper = async (paperId) => {
  const response = await apiClient.get(`/papers/${paperId}`)
  return response.data
}

/**
 * Delete a paper
 * @param {string} paperId - Paper ID
 * @returns {Promise}
 */
export const deletePaper = async (paperId) => {
  const response = await apiClient.delete(`/papers/${paperId}`)
  return response.data
}

// ===== Annotations API =====

/**
 * Create a new annotation
 * @param {Object} annotation - Annotation data
 * @returns {Promise} Created annotation
 */
export const createAnnotation = async (annotation) => {
  const response = await apiClient.post('/annotations', annotation)
  return response.data
}

/**
 * Get all annotations for a paper
 * @param {string} paperId - Paper ID
 * @returns {Promise} Array of annotations
 */
export const getPaperAnnotations = async (paperId) => {
  const response = await apiClient.get(`/annotations/paper/${paperId}`)
  return response.data
}

/**
 * Update an annotation
 * @param {string} annotationId - Annotation ID
 * @param {Object} updates - Fields to update
 * @returns {Promise} Updated annotation
 */
export const updateAnnotation = async (annotationId, updates) => {
  const response = await apiClient.patch(`/annotations/${annotationId}`, updates)
  return response.data
}

/**
 * Delete an annotation
 * @param {string} annotationId - Annotation ID
 * @returns {Promise}
 */
export const deleteAnnotation = async (annotationId) => {
  const response = await apiClient.delete(`/annotations/${annotationId}`)
  return response.data
}

// ===== Chat API =====

/**
 * Create a new chat session
 * @param {string} paperId - Paper ID
 * @param {string} title - Session title
 * @returns {Promise} Created session
 */
export const createChatSession = async (paperId, title = 'New Chat') => {
  const response = await apiClient.post('/chat/sessions', { paper_id: paperId, title })
  return response.data
}

/**
 * Get all chat sessions for a paper
 * @param {string} paperId - Paper ID
 * @returns {Promise} Array of sessions
 */
export const getPaperSessions = async (paperId) => {
  const response = await apiClient.get(`/chat/sessions/paper/${paperId}`)
  return response.data
}

/**
 * Update a chat session
 * @param {string} sessionId - Session ID
 * @param {Object} updates - Fields to update
 * @returns {Promise} Updated session
 */
export const updateChatSession = async (sessionId, updates) => {
  const response = await apiClient.patch(`/chat/sessions/${sessionId}`, updates)
  return response.data
}

/**
 * Delete a chat session
 * @param {string} sessionId - Session ID
 * @returns {Promise}
 */
export const deleteChatSession = async (sessionId) => {
  const response = await apiClient.delete(`/chat/sessions/${sessionId}`)
  return response.data
}

/**
 * Get all messages in a chat session
 * @param {string} sessionId - Session ID
 * @returns {Promise} Array of messages
 */
export const getSessionMessages = async (sessionId) => {
  const response = await apiClient.get(`/chat/sessions/${sessionId}/messages`)
  return response.data
}

/**
 * Send a message in a chat session
 * @param {string} sessionId - Session ID
 * @param {string} message - Message content
 * @param {boolean} includeAnnotations - Whether to include annotations in context
 * @returns {Promise} Message and response
 */
export const sendMessage = async (sessionId, message, includeAnnotations = true) => {
  const response = await apiClient.post('/chat/messages', {
    session_id: sessionId,
    message,
    include_annotations: includeAnnotations,
  })
  return response.data
}

// ===== Status API =====

/**
 * Check API status
 * @returns {Promise} Status information
 */
export const checkStatus = async () => {
  const response = await apiClient.get('/')
  return response.data
}

export default {
  uploadPaper,
  getPapers,
  getPaper,
  deletePaper,
  createAnnotation,
  getPaperAnnotations,
  updateAnnotation,
  deleteAnnotation,
  createChatSession,
  getPaperSessions,
  updateChatSession,
  deleteChatSession,
  getSessionMessages,
  sendMessage,
  checkStatus,
}
