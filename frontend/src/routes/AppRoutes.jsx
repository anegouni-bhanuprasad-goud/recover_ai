import { Routes, Route, Navigate } from 'react-router-dom'

import Login from '../pages/auth/Login'
import OAuthCallback from '../pages/auth/OAuthCallback'
import Unauthorized from '../pages/auth/Unauthorized'
import PlaceholderPage from '../pages/common/PlaceholderPage'

import AdminDashboard from '../pages/admin/Dashboard'
import AccessControl from '../pages/admin/AccessControl'

import ManagerDashboard from '../pages/manager/Dashboard'
import RecoveryAgentDashboard from '../pages/recovery-agent/Dashboard'

import AdminLayout from '../layouts/AdminLayout'
import ManagerLayout from '../layouts/ManagerLayout'
import AgentLayout from '../layouts/AgentLayout'
import DashboardLayout from '../layouts/DashboardLayout'

import Customers from '../pages/manager/Customers'

import ProtectedRoute from './ProtectedRoute'
import RoleRoute from './RoleRoute'
import CatchAll from './CatchAll'
import { useAuth } from '../context/AuthContext'


function SettingsLayout() {
  const { user } = useAuth()

  return <DashboardLayout role={user?.role} />
}


function AppRoutes() {
  return (
    <Routes>

      {/* =========================
          PUBLIC ROUTES
      ========================== */}

      <Route
        path="/login"
        element={<Login />}
      />

      <Route
        path="/oauth/callback"
        element={<OAuthCallback />}
      />

      <Route
        path="/unauthorized"
        element={<Unauthorized />}
      />


      {/* =========================
          AUTHENTICATED ROUTES
      ========================== */}

      <Route element={<ProtectedRoute />}>

        {/* =========================
            SETTINGS
        ========================== */}

        <Route
          path="/settings"
          element={<SettingsLayout />}
        >
          <Route
            index
            element={
              <PlaceholderPage
                title="Settings"
                description="Manage your account and notification preferences."
              />
            }
          />
        </Route>


        {/* =========================
            ADMIN
        ========================== */}

        <Route
          element={
            <RoleRoute allowedRoles={['ADMIN']} />
          }
        >
          <Route
            path="/admin"
            element={<AdminLayout />}
          >

            {/* /admin → /admin/dashboard */}
            <Route
              index
              element={
                <Navigate
                  to="dashboard"
                  replace
                />
              }
            />

            {/* Dashboard */}
            <Route
              path="dashboard"
              element={<AdminDashboard />}
            />

            {/* Access Control */}
            <Route
              path="access-control"
              element={<AccessControl />}
            />

            {/* Policy Management */}
            <Route
              path="policies"
              element={
                <PlaceholderPage
                  title="Policy Management"
                  description="Configure recovery policies and operational rules."
                />
              }
            />

          </Route>
        </Route>


        {/* =========================
            MANAGER
        ========================== */}

        <Route
          element={
            <RoleRoute allowedRoles={['MANAGER']}
            />
          }
        >
          <Route
            path="/manager"
            element={<ManagerLayout />}
          >

            {/* /manager → /manager/dashboard */}
            <Route
              index
              element={
                <Navigate
                  to="dashboard"
                  replace
                />
              }
            />

            {/* Dashboard */}
            <Route
              path="dashboard"
              element={<ManagerDashboard />}
            />

            {/* Customers */}
            <Route
              path="customers"
              element={
                // <PlaceholderPage
                //   title="Customers"
                //   description="View and manage customer records."
                // />
                <Customers />
              }
            />

            {/* Loans */}
            <Route
              path="loans"
              element={
                <PlaceholderPage
                  title="Loans"
                  description="Review loan accounts in your portfolio."
                />
              }
            />

            {/* Assignment Analytics */}
            <Route
              path="assignments"
              element={
                <PlaceholderPage
                  title="Assignment Analytics"
                  description="Track case assignments and recovery agent workload."
                />
              }
            />

          </Route>
        </Route>


        {/* =========================
            RECOVERY AGENT
        ========================== */}

        <Route
          element={
            <RoleRoute
              allowedRoles={['RECOVERY_AGENT']}
            />
          }
        >
          <Route
            path="/recovery-agent"
            element={<AgentLayout />}
          >

            {/* /recovery-agent → dashboard */}
            <Route
              index
              element={
                <Navigate
                  to="dashboard"
                  replace
                />
              }
            />

            {/* Dashboard */}
            <Route
              path="dashboard"
              element={<RecoveryAgentDashboard />}
            />

          </Route>
        </Route>

      </Route>


      {/* =========================
          DEFAULT ROUTE
      ========================== */}

      <Route
        path="/"
        element={
          <Navigate
            to="/login"
            replace
          />
        }
      />


      {/* =========================
          CATCH ALL
      ========================== */}

      <Route
        path="*"
        element={<CatchAll />}
      />

    </Routes>
  )
}

export default AppRoutes