import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import { api } from '../services/api'

export const useAuthStore = create(
  persist(
    (set, get) => ({
      user: null,
      token: null,
      refreshToken: null,
      isLoading: false,
      isAuthenticated: false,

      login: async (credentials) => {
        set({ isLoading: true })
        try {
          const response = await api.post('/auth/login', credentials)
          const { user, access_token, refresh_token } = response.data

          // Set the token in the API service
          api.defaults.headers.common['Authorization'] = `Bearer ${access_token}`

          set({
            user,
            token: access_token,
            refreshToken: refresh_token,
            isAuthenticated: true,
            isLoading: false,
          })

          return { success: true, user }
        } catch (error) {
          set({ isLoading: false })
          const message = error.response?.data?.error || 'Login failed'
          return { success: false, error: message }
        }
      },

      register: async (userData) => {
        set({ isLoading: true })
        try {
          const response = await api.post('/auth/register', userData)
          const { user, access_token, refresh_token } = response.data

          // Set the token in the API service
          api.defaults.headers.common['Authorization'] = `Bearer ${access_token}`

          set({
            user,
            token: access_token,
            refreshToken: refresh_token,
            isAuthenticated: true,
            isLoading: false,
          })

          return { success: true, user }
        } catch (error) {
          set({ isLoading: false })
          const message = error.response?.data?.error || 'Registration failed'
          return { success: false, error: message }
        }
      },

      logout: () => {
        // Remove token from API headers
        delete api.defaults.headers.common['Authorization']

        set({
          user: null,
          token: null,
          refreshToken: null,
          isAuthenticated: false,
          isLoading: false,
        })
      },

      refreshAccessToken: async () => {
        const { refreshToken } = get()
        if (!refreshToken) {
          get().logout()
          return false
        }

        try {
          const response = await api.post('/auth/refresh', null, {
            headers: {
              Authorization: `Bearer ${refreshToken}`
            }
          })

          const { access_token } = response.data

          // Update the token in the API service
          api.defaults.headers.common['Authorization'] = `Bearer ${access_token}`

          set({ token: access_token })
          return true
        } catch (error) {
          get().logout()
          return false
        }
      },

      updateUser: (userData) => {
        set((state) => ({
          user: { ...state.user, ...userData }
        }))
      },

      // Initialize auth state from stored token
      initializeAuth: async () => {
        const { token } = get()
        if (!token) {
          set({ isLoading: false })
          return
        }

        // Set token in API headers
        api.defaults.headers.common['Authorization'] = `Bearer ${token}`

        try {
          // Verify token is still valid
          const response = await api.get('/auth/me')
          const { user } = response.data

          set({
            user,
            isAuthenticated: true,
            isLoading: false,
          })
        } catch (error) {
          // Token is invalid, try to refresh
          const refreshed = await get().refreshAccessToken()
          if (!refreshed) {
            get().logout()
          } else {
            // Try getting user info again
            try {
              const response = await api.get('/auth/me')
              const { user } = response.data

              set({
                user,
                isAuthenticated: true,
                isLoading: false,
              })
            } catch (error) {
              get().logout()
            }
          }
        }
      },

      changePassword: async (passwords) => {
        try {
          await api.post('/auth/change-password', passwords)
          return { success: true }
        } catch (error) {
          const message = error.response?.data?.error || 'Password change failed'
          return { success: false, error: message }
        }
      },
    }),
    {
      name: 'auth-storage',
      partialize: (state) => ({
        token: state.token,
        refreshToken: state.refreshToken,
        user: state.user,
        isAuthenticated: state.isAuthenticated,
      }),
    }
  )
)

// Auto-initialize auth when store is created
useAuthStore.getState().initializeAuth()