import { useState } from 'react'
import { AlignStartHorizontal, AlignStartVertical, Eye, EyeOff, Lock, Mail } from 'lucide-react'
import { Navigate, useNavigate } from 'react-router-dom'

import { useAuth } from '../../context/AuthContext'
import authService from '../../services/authService'

const ROLE_HOME = {
    ADMIN: '/admin/dashboard',
    MANAGER: '/manager/dashboard',
    RECOVERY_AGENT: '/recovery-agent/dashboard',
}

function Login() {
    const navigate = useNavigate()
    const { login, user, isAuthenticated, isLoading: isAuthLoading } = useAuth()

    const [formData, setFormData] = useState({
        email: '',
        password: '',
    })

    const [showPassword, setShowPassword] = useState(false)
    const [isLoading, setIsLoading] = useState(false)
    const [error, setError] = useState('')

    if (isAuthLoading) {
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

    const handleChange = (event) => {
        const { name, value } = event.target

        setFormData((previous) => ({
            ...previous,
            [name]: value,
        }))

        setError('')
    }

    const handleSubmit = async (event) => {
        event.preventDefault()

        if (!formData.email || !formData.password) {
            setError('Please enter your email and password.')
            return
        }

        try {
            setIsLoading(true)
            setError('')

            const data = await login(formData)

            const routes = {
                ADMIN: '/admin/dashboard',
                MANAGER: '/manager/dashboard',
                RECOVERY_AGENT: '/recovery-agent/dashboard',
            }

            const destination = routes[data.user.role]

            if (!destination) {
                throw new Error('Invalid user role.')
            }

            navigate(destination)
        } catch (error) {
            const message =
                error.response?.data?.detail ||
                error.message ||
                'Invalid email or password.'

            setError(message)
        } finally {
            setIsLoading(false)
        }
    }

    const handleGoogleLogin = () => {
        authService.loginWithGoogle()
    }

    return (
        <div className="flex min-h-screen bg-gray-100">

            {/* Left branding section */}
            <div className="hidden w-1/2 flex-col justify-between bg-gray-950 p-15 text-white lg:flex">

                {/* Logo */}
                <div className='pl-12.5'>
                    <div className="flex items-center">
                        <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-white font-bold text-gray-950 text-4xl">
                            R
                        </div>

                        <div>
                            <h1 className="text-2xl font-bold pt-5 pr-5">
                                Recover.ai
                            </h1>

                            <p className="text-m text-gray-400 top-">
                                Loan Recovery Intelligence Platform
                            </p>
                        </div>
                    </div>
                </div>

                {/* Branding content */}
                <div className="max-w-lg">
                    <p className="mb-4 text-sm font-medium uppercase tracking-widest text-gray-400">
                        Intelligent Loan Recovery
                    </p>

                    <h2 className="text-5xl font-bold leading-tight">
                        Smarter recovery.
                        <br />
                        Better decisions.
                    </h2>

                    <p className="mt-6 text-lg leading-8 text-gray-400">
                        Use predictive analytics and intelligent
                        automation to prioritize loan recovery
                        and improve operational efficiency.
                    </p>
                </div>

                {/* Footer */}
                <p className="text-sm text-gray-500">
                    Authorized personnel only
                </p>

            </div>

            {/* Login section */}
            <div className="flex w-full items-center justify-center px-6 py-12 lg:w-1/2">

                <div className="w-full max-w-md">

                    {/* Main title */}
                    <div className="mb-10 text-center">

                        {/* <div className="block text-4xl font-bold tracking-tight text-gray-900">
                            Recover.ai
                        </div> */}

                        <div className="mt-3 text-xl font-medium text-gray-600">
                            Loan Recovery Intelligence Platform
                        </div>

                    </div>

                    {/* Welcome heading */}
                    <div className="mb-8 text-center">

                        <p className="mt-2 text-gray-500">
                            Sign in to access the recovery platform.
                        </p>

                        <h2 className="text-3xl font-bold tracking-tight text-gray-950">
                            Welcome back
                        </h2>

                    </div>

                    {/* Error */}
                    {error && (
                        <div className="mb-6 rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
                            {error}
                        </div>
                    )}

                    {/* Login form */}
                    <form
                        onSubmit={handleSubmit}
                        className="space-y-5"
                    >

                        {/* Email */}
                        <div className="text-left">

                            <label
                                htmlFor="email"
                                className="mb-2 block text-sm font-medium text-gray-700"
                            >
                                Email address
                            </label>

                            <div className="relative">

                                <Mail
                                    size={18}
                                    className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400"
                                />

                                <input
                                    id="email"
                                    name="email"
                                    type="email"
                                    value={formData.email}
                                    onChange={handleChange}
                                    placeholder="name@bank.com"
                                    autoComplete="email"
                                    className="w-full rounded-lg border border-gray-300 bg-white py-3 pl-10 pr-4 text-sm outline-none transition focus:border-gray-900 focus:ring-2 focus:ring-gray-900/10"
                                />

                            </div>

                        </div>

                        {/* Password */}
                        <div className="text-left">

                            <label
                                htmlFor="password"
                                className="mb-2 block text-sm font-medium text-gray-700"
                            >
                                Password
                            </label>

                            <div className="relative">

                                <Lock
                                    size={18}
                                    className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400"
                                />

                                <input
                                    id="password"
                                    name="password"
                                    type={
                                        showPassword
                                            ? 'text'
                                            : 'password'
                                    }
                                    value={formData.password}
                                    onChange={handleChange}
                                    placeholder="Enter your password"
                                    autoComplete="current-password"
                                    className="w-full rounded-lg border border-gray-300 bg-white py-3 pl-10 pr-12 text-sm outline-none transition focus:border-gray-900 focus:ring-2 focus:ring-gray-900/10"
                                />

                                <button
                                    type="button"
                                    onClick={() =>
                                        setShowPassword(
                                            (value) => !value,
                                        )
                                    }
                                    className="absolute right-3 top-1/2 -translate-y-1/2 text-gray-400 hover:text-gray-700"
                                    aria-label={
                                        showPassword
                                            ? 'Hide password'
                                            : 'Show password'
                                    }
                                >
                                    {showPassword ? (
                                        <EyeOff size={18} />
                                    ) : (
                                        <Eye size={18} />
                                    )}
                                </button>

                            </div>

                        </div>

                        {/* Forgot password */}
                        <div className="flex justify-end">

                            <button
                                type="button"
                                className="text-sm font-medium text-gray-700 hover:text-black"
                            >
                                Forgot password?
                            </button>

                        </div>

                        {/* Sign in */}
                        <button
                            type="submit"
                            disabled={isLoading}
                            className="w-full rounded-lg bg-gray-950 px-4 py-3 text-sm font-semibold text-white transition hover:bg-gray-800 disabled:cursor-not-allowed disabled:opacity-60"
                        >
                            {isLoading
                                ? 'Signing in...'
                                : 'Sign in'}
                        </button>

                    </form>

                    {/* Divider */}
                    <div className="my-7 flex items-center gap-4">

                        <div className="h-px flex-1 bg-gray-200" />

                        <span className="text-xs text-gray-400">
                            OR
                        </span>

                        <div className="h-px flex-1 bg-gray-200" />

                    </div>

                    {/* Google OAuth */}
                    <button
                        type="button"
                        onClick={handleGoogleLogin}
                        className="flex w-full items-center justify-center gap-3 rounded-lg border border-gray-300 bg-white px-4 py-3 text-sm font-medium text-gray-700 transition hover:bg-gray-50"
                    >
                        <span className="text-base font-bold">
                            G
                        </span>

                        Continue with Google
                    </button>

                    {/* Security notice */}
                    <p className="mt-8 text-center text-xs leading-5 text-gray-400">
                        This system is restricted to authorized bank
                        personnel. All activities may be monitored
                        and recorded.
                    </p>

                </div>

            </div>

        </div>
    )
}

export default Login