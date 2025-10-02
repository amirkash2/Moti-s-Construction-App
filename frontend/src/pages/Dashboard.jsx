import { useQuery } from 'react-query'
import { projectsAPI } from '../services/api'
import { useAuthStore } from '../hooks/useAuthStore'
import LoadingSpinner from '../components/LoadingSpinner'
import {
  FolderIcon,
  ClockIcon,
  CheckCircleIcon,
  XCircleIcon,
  DocumentIcon,
} from '@heroicons/react/24/outline'

const Dashboard = () => {
  const { user } = useAuthStore()

  const { data, isLoading, error } = useQuery(
    'dashboard-data',
    () => projectsAPI.getDashboardData(),
    {
      select: (response) => response.data,
    }
  )

  if (isLoading) {
    return (
      <div className="flex justify-center items-center h-64">
        <LoadingSpinner size="lg" />
      </div>
    )
  }

  if (error) {
    return (
      <div className="p-6">
        <div className="alert-error">
          Failed to load dashboard data
        </div>
      </div>
    )
  }

  const stats = data?.stats || {}
  const recentProjects = data?.recent_projects || []

  const statCards = [
    {
      name: 'Total Projects',
      value: stats.total_projects || 0,
      icon: FolderIcon,
      color: 'text-blue-600 bg-blue-100',
    },
    {
      name: 'Pending Reviews',
      value: stats.pending_reviews || 0,
      icon: ClockIcon,
      color: 'text-yellow-600 bg-yellow-100',
    },
    {
      name: 'Approved Projects',
      value: stats.approved_projects || 0,
      icon: CheckCircleIcon,
      color: 'text-green-600 bg-green-100',
    },
    {
      name: 'Rejected Projects',
      value: stats.rejected_projects || 0,
      icon: XCircleIcon,
      color: 'text-red-600 bg-red-100',
    },
  ]

  const getStatusBadge = (status) => {
    const statusClasses = {
      planning: 'status-pending',
      in_review: 'status-in-review',
      approved: 'status-approved',
      on_hold: 'status-pending',
      rejected: 'status-rejected',
      completed: 'status-approved',
    }
    return statusClasses[status] || 'status-pending'
  }

  return (
    <div className="p-6 max-w-7xl mx-auto">
      {/* Welcome Section */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">
          Welcome back, {user?.first_name}!
        </h1>
        <p className="mt-2 text-gray-600">
          Here's your construction project review overview for today.
        </p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        {statCards.map((stat) => {
          const Icon = stat.icon
          return (
            <div key={stat.name} className="card">
              <div className="card-content">
                <div className="flex items-center">
                  <div className={`rounded-lg p-3 ${stat.color}`}>
                    <Icon className="h-6 w-6" />
                  </div>
                  <div className="ml-4">
                    <p className="text-sm font-medium text-gray-500">{stat.name}</p>
                    <p className="text-2xl font-bold text-gray-900">{stat.value}</p>
                  </div>
                </div>
              </div>
            </div>
          )
        })}
      </div>

      {/* Recent Projects */}
      <div className="card">
        <div className="card-header">
          <h2 className="text-xl font-semibold text-gray-900">Recent Projects</h2>
          <p className="text-sm text-gray-500">Latest project activity and updates</p>
        </div>
        <div className="card-content">
          {recentProjects.length === 0 ? (
            <div className="text-center py-8">
              <FolderIcon className="mx-auto h-12 w-12 text-gray-400" />
              <h3 className="mt-2 text-sm font-medium text-gray-900">No projects</h3>
              <p className="mt-1 text-sm text-gray-500">
                Get started by creating a new project.
              </p>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <table className="min-w-full divide-y divide-gray-200">
                <thead className="bg-gray-50">
                  <tr>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Project
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Status
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Drawings
                    </th>
                    <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                      Updated
                    </th>
                  </tr>
                </thead>
                <tbody className="bg-white divide-y divide-gray-200">
                  {recentProjects.map((project) => (
                    <tr key={project.id} className="hover:bg-gray-50">
                      <td className="px-6 py-4 whitespace-nowrap">
                        <div className="flex items-center">
                          <DocumentIcon className="h-5 w-5 text-gray-400 mr-3" />
                          <div>
                            <div className="text-sm font-medium text-gray-900">
                              {project.name}
                            </div>
                            <div className="text-sm text-gray-500">
                              #{project.project_number}
                            </div>
                          </div>
                        </div>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap">
                        <span className={`badge ${getStatusBadge(project.status)}`}>
                          {project.status.replace('_', ' ')}
                        </span>
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                        {project.approved_drawings}/{project.total_drawings} approved
                      </td>
                      <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                        {new Date(project.updated_at).toLocaleDateString()}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </div>

      {/* Quick Actions */}
      <div className="mt-8 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        <div className="card hover:shadow-lg transition-shadow cursor-pointer">
          <div className="card-content">
            <div className="flex items-center">
              <div className="rounded-lg p-3 bg-primary-100 text-primary-600">
                <FolderIcon className="h-6 w-6" />
              </div>
              <div className="ml-4">
                <h3 className="text-lg font-medium text-gray-900">New Project</h3>
                <p className="text-sm text-gray-500">Create a new construction project</p>
              </div>
            </div>
          </div>
        </div>

        <div className="card hover:shadow-lg transition-shadow cursor-pointer">
          <div className="card-content">
            <div className="flex items-center">
              <div className="rounded-lg p-3 bg-green-100 text-green-600">
                <DocumentIcon className="h-6 w-6" />
              </div>
              <div className="ml-4">
                <h3 className="text-lg font-medium text-gray-900">Upload Drawings</h3>
                <p className="text-sm text-gray-500">Submit drawings for review</p>
              </div>
            </div>
          </div>
        </div>

        <div className="card hover:shadow-lg transition-shadow cursor-pointer">
          <div className="card-content">
            <div className="flex items-center">
              <div className="rounded-lg p-3 bg-purple-100 text-purple-600">
                <CheckCircleIcon className="h-6 w-6" />
              </div>
              <div className="ml-4">
                <h3 className="text-lg font-medium text-gray-900">Review Queue</h3>
                <p className="text-sm text-gray-500">Review pending submissions</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default Dashboard