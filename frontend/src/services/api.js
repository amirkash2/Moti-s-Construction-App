import axios from 'axios'

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:5000'

export const api = axios.create({
  baseURL: `${API_BASE_URL}/api`,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    // Token is set in auth store, so it should already be in headers
    return config
  },
  (error) => {
    return Promise.reject(error)
  }
)

// Response interceptor to handle token refresh
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config

    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true

      // Import here to avoid circular dependency
      const { useAuthStore } = await import('../hooks/useAuthStore')
      const refreshed = await useAuthStore.getState().refreshAccessToken()

      if (refreshed) {
        return api(originalRequest)
      }
    }

    return Promise.reject(error)
  }
)

// API service functions
export const authAPI = {
  login: (credentials) => api.post('/auth/login', credentials),
  register: (userData) => api.post('/auth/register', userData),
  refreshToken: () => api.post('/auth/refresh'),
  getCurrentUser: () => api.get('/auth/me'),
  changePassword: (passwords) => api.post('/auth/change-password', passwords),
}

export const projectsAPI = {
  getProjects: (params = {}) => api.get('/projects', { params }),
  getProject: (id) => api.get(`/projects/${id}`),
  createProject: (data) => api.post('/projects', data),
  updateProject: (id, data) => api.put(`/projects/${id}`, data),
  assignReviewer: (id, reviewerId) => api.post(`/projects/${id}/assign`, { reviewer_id: reviewerId }),
  getDashboardData: () => api.get('/projects/dashboard'),
}

export const drawingsAPI = {
  uploadDrawings: (formData) =>
    api.post('/drawings/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    }),
  getDrawing: (id) => api.get(`/drawings/${id}`),
  updateDrawing: (id, data) => api.put(`/drawings/${id}`, data),
  deleteDrawing: (id) => api.delete(`/drawings/${id}`),
  downloadDrawing: (id) => api.get(`/drawings/${id}/file`, { responseType: 'blob' }),
  getProjectDrawings: (projectId, params = {}) =>
    api.get(`/drawings/project/${projectId}`, { params }),
}

export const reviewsAPI = {
  createReview: (data) => api.post('/reviews', data),
  getReview: (id) => api.get(`/reviews/${id}`),
  updateReview: (id, data) => api.put(`/reviews/${id}`, data),
  addComment: (reviewId, data) => api.post(`/reviews/${reviewId}/comments`, data),
  updateComment: (commentId, data) => api.put(`/reviews/comments/${commentId}`, data),
  getDrawingReviews: (drawingId) => api.get(`/reviews/drawing/${drawingId}`),
}

export const usersAPI = {
  getUsers: (params = {}) => api.get('/users', { params }),
  getUser: (id) => api.get(`/users/${id}`),
  updateUser: (id, data) => api.put(`/users/${id}`, data),
  deactivateUser: (id) => api.post(`/users/${id}/deactivate`),
  activateUser: (id) => api.post(`/users/${id}/activate`),
  getReviewers: () => api.get('/users/reviewers'),
}

export const complianceAPI = {
  getComplianceRules: (params = {}) => api.get('/compliance/rules', { params }),
  runComplianceCheck: (drawingId) => api.post(`/compliance/check/${drawingId}`),
  getDrawingComplianceChecks: (drawingId) => api.get(`/compliance/checks/${drawingId}`),
  updateComplianceCheck: (checkId, data) => api.put(`/compliance/checks/${checkId}`, data),
  createComplianceRule: (data) => api.post('/compliance/rules', data),
  getCaliforniaCodes: () => api.get('/compliance/california-codes'),
}