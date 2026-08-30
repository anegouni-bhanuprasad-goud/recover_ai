import { NavLink } from 'react-router-dom'
import {
    LayoutDashboard,
    Users,
    FileText,
    Landmark,
    BarChart3,
    ShieldCheck,
    Settings,
    X,
} from 'lucide-react'
import LogoutButton from './LogoutButton'

const navigation = {
    ADMIN: [
        {
            name: 'Dashboard',
            path: '/admin/dashboard',
            icon: LayoutDashboard,
        },
        {
            name: 'Access Control',
            path: '/admin/access-control',
            icon: ShieldCheck,
        },
        {
            name: 'Policy Management',
            path: '/admin/policies',
            icon: FileText,
        },
    ],

    MANAGER: [
        {
            name: 'Dashboard',
            path: '/manager/dashboard',
            icon: LayoutDashboard,
        },
        {
            name: 'Members',
            path: '/manager/customers',
            icon: Users,
        },
        {
            name: 'Loans',
            path: '/manager/loans',
            icon: Landmark,
        },
        {
            name: 'Assignment Analytics',
            path: '/manager/assignments',
            icon: BarChart3,
        },
    ],

    RECOVERY_AGENT: [
        {
            name: 'Dashboard',
            path: '/recovery-agent/dashboard',
            icon: LayoutDashboard,
        },
    ],
}

function Sidebar({ role, isOpen, onClose }) {
    const items = navigation[role] || []

    return (
        <>
            {/* Mobile overlay */}
            {isOpen && (
                <div
                    className="fixed inset-0 z-40 bg-black/40 lg:hidden"
                    onClick={onClose}
                />
            )}

            <aside
                className={`
          fixed left-0 top-0 z-50 flex h-screen w-64 flex-col
          border-r border-gray-200 bg-white
          transition-transform duration-300
          lg:static lg:translate-x-0
          ${isOpen ? 'translate-x-0' : '-translate-x-full'}
        `}
            >
                {/* Logo */}
                <div className="flex h-16 items-center justify-between border-b px-6">
                    <div>
                        <h1 className="text-xl font-bold text-gray-900">
                            BFSI
                        </h1>
                    </div>

                    <button
                        onClick={onClose}
                        className="lg:hidden"
                        aria-label="Close sidebar"
                    >
                        <X size={20} />
                    </button>
                </div>

                {/* Navigation */}
                <nav className="flex-1 space-y-1 p-4">
                    {items.map((item) => {
                        const Icon = item.icon

                        return (
                            <NavLink
                                key={item.path}
                                to={item.path}
                                onClick={onClose}
                                className={({ isActive }) =>
                                    `flex items-center gap-3 rounded-lg px-4 py-3 text-sm font-medium transition ${isActive
                                        ? 'bg-gray-900 text-white'
                                        : 'text-gray-600 hover:bg-gray-100 hover:text-gray-900'
                                    }`
                                }
                            >
                                <Icon size={19} />
                                <span>{item.name}</span>
                            </NavLink>
                        )
                    })}
                </nav>

                {/* Bottom */}
                <div className="space-y-1 border-t p-4">
                    <NavLink
                        to="/settings"
                        className="flex items-center gap-3 rounded-lg px-4 py-3 text-sm text-gray-600 hover:bg-gray-100"
                    >
                        <Settings size={19} />
                        Settings
                    </NavLink>

                    <LogoutButton />
                </div>
            </aside>
        </>
    )
}

export default Sidebar