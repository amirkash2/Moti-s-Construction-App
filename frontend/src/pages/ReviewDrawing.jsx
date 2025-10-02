import { useParams } from 'react-router-dom'
import LoadingSpinner from '../components/LoadingSpinner'

const ReviewDrawing = () => {
  const { id } = useParams()

  return (
    <div className="p-6 max-w-7xl mx-auto">
      <div className="card">
        <div className="card-header">
          <h1 className="text-2xl font-bold">Review Drawing</h1>
          <p className="text-gray-600">Drawing ID: {id}</p>
        </div>
        <div className="card-content">
          <div className="text-center py-12">
            <p className="text-gray-500">Drawing review interface with annotation tools - Implementation in progress</p>
            <div className="mt-4">
              <LoadingSpinner size="sm" />
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default ReviewDrawing