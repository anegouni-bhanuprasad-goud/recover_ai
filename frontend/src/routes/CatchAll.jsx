import { Navigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

const ROLE_HOME = {
  ADMIN: '/admin/dashboard',
  MANAGER: '/manager/dashboard',
  RECOVERY_AGENT: '/recovery-agent/dashboard',
}

function CatchAll() {
  const { isAuthenticated, user, isLoading } = useAuth()

  if (isLoading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-gray-100">
        <div className="text-sm text-gray-500">
          Loading...
        </div>
      </div>
    )
  }

  if (isAuthenticated && user?.role && ROLE_HOME[user.role]) {
    return <Navigate to={ROLE_HOME[user.role]} replace />
  }

  return <Navigate to="/login" replace />
}

export default CatchAll
