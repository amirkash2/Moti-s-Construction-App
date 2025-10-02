import LoadingSpinner from '../components/LoadingSpinner'
import { DocumentIcon } from '@heroicons/react/24/outline'

const Drawings = () => {
  return (
    <div className="p-6 max-w-7xl mx-auto">
      <div className="mb-6">
        <h1 className="text-3xl font-bold text-gray-900">Drawings</h1>
        <p className="text-gray-600">View and manage construction drawings</p>
      </div>

      <div className="card">
        <div className="card-content">
          <div className="text-center py-12">
            <DocumentIcon className="mx-auto h-12 w-12 text-gray-400" />
            <h3 className="mt-2 text-lg font-medium text-gray-900">Drawings Management</h3>
            <p className="mt-1 text-sm text-gray-500">
              Drawing list and management features - Implementation in progress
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

export default Drawings