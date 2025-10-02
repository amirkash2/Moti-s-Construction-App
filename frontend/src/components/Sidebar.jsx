import { Link, useLocation } from 'react-router-dom'
import { useAuthStore } from '../hooks/useAuthStore'
import {
  HomeIcon,
  FolderIcon,
  DocumentIcon,
  UsersIcon,
  CogIcon,
  CheckCircleIcon,
  ClipboardDocumentListIcon,
} from '@heroicons/react/24/outline'
import clsx from 'clsx'

const Sidebar = () => {
  const location = useLocation()
  const { user } = useAuthStore()

  const navigation = [
    {
      name: 'Dashboard',
      href: '/dashboard',
      icon: HomeIcon,
      current: location.pathname === '/dashboard' || location.pathname === '/',
    },
    {
      name: 'Projects',
      href: '/projects',
      icon: FolderIcon,
      current: location.pathname.startsWith('/projects'),
    },
    {
      name: 'Drawings',
      href: '/drawings',
      icon: DocumentIcon,
      current: location.pathname.startsWith('/drawings'),
    },
  ]

  // Add admin/reviewer only navigation
  if (user?.role === 'admin' || user?.role === 'reviewer') {
    navigation.push({
      name: 'Users',
      href: '/users',
      icon: UsersIcon,
      current: location.pathname.startsWith('/users'),
    })
  }

  navigation.push({
    name: 'Settings',
    href: '/settings',
    icon: CogIcon,
    current: location.pathname.startsWith('/settings'),
  })

  return (
    <div className="bg-white w-64 min-h-screen shadow-lg">
      <div className="flex flex-col h-full">
        {/* Logo */}
        <div className="flex items-center justify-center h-16 px-4 border-b border-gray-200">
          <div className="flex items-center space-x-2">
            <ClipboardDocumentListIcon className="h-8 w-8 text-primary-600" />
            <span className="text-xl font-bold text-gray-900">DrawingReviewer</span>
          </div>
        </div>

        {/* User info */}
        <div className="px-4 py-4 border-b border-gray-200">
          <div className="flex items-center space-x-3">
            <div className="flex-shrink-0">
              <div className="w-10 h-10 bg-primary-100 rounded-full flex items-center justify-center">
                <span className="text-sm font-medium text-primary-800">
                  {user?.first_name?.[0]}{user?.last_name?.[0]}
                </span>
              </div>
            </div>
            <div className="flex-1 min-w-0">
              <p className="text-sm font-medium text-gray-900 truncate">
                {user?.full_name}
              </p>
              <p className="text-xs text-gray-500 capitalize">
                {user?.role}
              </p>
            </div>
          </div>
        </div>

        {/* Navigation */}
        <nav className="flex-1 px-4 py-6 space-y-2">
          {navigation.map((item) => {
            const Icon = item.icon
            return (
              <Link
                key={item.name}
                to={item.href}
                className={clsx(
                  'group flex items-center px-3 py-2 text-sm font-medium rounded-md transition-colors',
                  item.current
                    ? 'bg-primary-100 text-primary-900'
                    : 'text-gray-600 hover:bg-gray-100 hover:text-gray-900'
                )}
              >
                <Icon
                  className={clsx(
                    'mr-3 h-5 w-5 flex-shrink-0',
                    item.current ? 'text-primary-500' : 'text-gray-400 group-hover:text-gray-500'
                  )}
                />
                {item.name}
              </Link>
            )
          })}
        </nav>

        {/* Role badge */}
        <div className="px-4 py-4 border-t border-gray-200">
          <div className="flex items-center justify-between">
            <span className="text-xs text-gray-500">California Construction</span>
            <div className={clsx(
              'px-2 py-1 text-xs font-medium rounded-full',
              user?.role === 'admin' && 'bg-purple-100 text-purple-800',
              user?.role === 'reviewer' && 'bg-blue-100 text-blue-800',
              user?.role === 'submitter' && 'bg-green-100 text-green-800'
            )}>
              {user?.role}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default Sidebar