import { useState } from 'react'
import { Outlet } from 'react-router-dom'

import Sidebar from '../components/common/Sidebar'
import Header from '../components/common/Header'

function DashboardLayout({ role }) {
  const [sidebarOpen, setSidebarOpen] = useState(false)

  return (
    <div className="flex min-h-screen bg-gray-50">

      <Sidebar
        role={role}
        isOpen={sidebarOpen}
        onClose={() => setSidebarOpen(false)}
      />

      <div className="flex min-w-0 flex-1 flex-col">

        <Header
          onMenuClick={() => setSidebarOpen(true)}
        />

        <main className="flex-1 overflow-auto p-4 lg:p-6">
          <Outlet />
        </main>

      </div>

    </div>
  )
}

export default DashboardLayout