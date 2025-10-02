import { Routes, Route, Navigate } from 'react-router-dom'
import { useAuthStore } from './hooks/useAuthStore'
import { Toaster } from 'react-hot-toast'

// Layout components
import Layout from './components/Layout'
import AuthLayout from './components/AuthLayout'

// Auth pages
import Login from './pages/auth/Login'
import Register from './pages/auth/Register'

// App pages
import Dashboard from './pages/Dashboard'
import Projects from './pages/Projects'
import ProjectDetail from './pages/ProjectDetail'
import Drawings from './pages/Drawings'
import DrawingDetail from './pages/DrawingDetail'
import ReviewDrawing from './pages/ReviewDrawing'
import Users from './pages/Users'
import Settings from './pages/Settings'

// Loading component
import LoadingSpinner from './components/LoadingSpinner'

function App() {
  const { user, isLoading, isAuthenticated } = useAuthStore()

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <LoadingSpinner size="lg" />
      </div>
    )
  }

  return (
    <>
      <Toaster
        position="top-right"
        toastOptions={{
          duration: 4000,
          style: {
            background: '#363636',
            color: '#fff',
          },
          success: {
            style: {
              background: '#10b981',
            },
          },
          error: {
            style: {
              background: '#ef4444',
            },
          },
        }}
      />

      <Routes>
        {!isAuthenticated ? (
          // Auth routes
          <>
            <Route path="/auth" element={<AuthLayout />}>
              <Route path="login" element={<Login />} />
              <Route path="register" element={<Register />} />
            </Route>
            <Route path="*" element={<Navigate to="/auth/login" replace />} />
          </>
        ) : (
          // App routes
          <>
            <Route path="/" element={<Layout />}>
              <Route index element={<Dashboard />} />
              <Route path="dashboard" element={<Dashboard />} />

              <Route path="projects" element={<Projects />} />
              <Route path="projects/:id" element={<ProjectDetail />} />

              <Route path="drawings" element={<Drawings />} />
              <Route path="drawings/:id" element={<DrawingDetail />} />
              <Route path="drawings/:id/review" element={<ReviewDrawing />} />

              {(user?.role === 'admin' || user?.role === 'reviewer') && (
                <Route path="users" element={<Users />} />
              )}

              <Route path="settings" element={<Settings />} />
            </Route>
            <Route path="/auth/*" element={<Navigate to="/" replace />} />
          </>
        )}
      </Routes>
    </>
  )
}

export default App