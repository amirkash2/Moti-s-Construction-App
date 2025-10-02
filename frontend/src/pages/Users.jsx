import LoadingSpinner from '../components/LoadingSpinner'
import { UsersIcon } from '@heroicons/react/24/outline'

const Users = () => {
  return (
    <div className="p-6 max-w-7xl mx-auto">
      <div className="mb-6">
        <h1 className="text-3xl font-bold text-gray-900">Users</h1>
        <p className="text-gray-600">Manage system users and permissions</p>
      </div>

      <div className="card">
        <div className="card-content">
          <div className="text-center py-12">
            <UsersIcon className="mx-auto h-12 w-12 text-gray-400" />
            <h3 className="mt-2 text-lg font-medium text-gray-900">User Management</h3>
            <p className="mt-1 text-sm text-gray-500">
              User administration features - Implementation in progress
            </p>
            <div className="mt-4">
              <LoadingSpinner size="sm" />
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default Users