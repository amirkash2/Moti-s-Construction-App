import { Outlet } from 'react-router-dom'
import { ClipboardDocumentListIcon } from '@heroicons/react/24/outline'

const AuthLayout = () => {
  return (
    <div className="min-h-screen flex">
      {/* Left side - Branding */}
      <div className="hidden lg:flex lg:w-1/2 bg-primary-600 items-center justify-center px-12">
        <div className="max-w-md text-center">
          <div className="flex justify-center mb-8">
            <ClipboardDocumentListIcon className="h-16 w-16 text-white" />
          </div>
          <h1 className="text-4xl font-bold text-white mb-4">
            DrawingReviewer
          </h1>
          <p className="text-xl text-primary-100 mb-8">
            California Building Code Compliance Review System
          </p>
          <div className="text-primary-200 space-y-2">
            <p>✓ Automated compliance checking</p>
            <p>✓ California seismic requirements</p>
            <p>✓ Streamlined review workflow</p>
            <p>✓ Professional collaboration tools</p>
          </div>
        </div>
      </div>

      {/* Right side - Auth forms */}
      <div className="flex-1 flex items-center justify-center px-6 py-12">
        <div className="w-full max-w-md">
          <div className="lg:hidden text-center mb-8">
            <ClipboardDocumentListIcon className="h-12 w-12 text-primary-600 mx-auto mb-4" />
            <h1 className="text-2xl font-bold text-gray-900">DrawingReviewer</h1>
            <p className="text-gray-600">Construction Review Platform</p>
          </div>
          <Outlet />
        </div>
      </div>
    </div>
  )
}

export default AuthLayout