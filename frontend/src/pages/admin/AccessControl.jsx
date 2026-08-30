import { useState } from 'react'
import {
    AlertTriangle,
    CheckCircle,
    Edit3,
    Plus,
    Search,
    Shield,
    Trash2,
    UserCog,
    X,
} from 'lucide-react'

import adminService from '../../services/adminService'

const emptyForm = {
    employee_code: '',
    first_name: '',
    last_name: '',
    email: '',
    phone: '',
    password: '',
    is_active: true,
}

function AccessControl() {
    const [userType, setUserType] = useState('admin')
    const [searchEmail, setSearchEmail] = useState('')
    const [searchResult, setSearchResult] = useState(null)

    const [showForm, setShowForm] = useState(false)
    const [editingUser, setEditingUser] = useState(null)

    const [formData, setFormData] = useState(emptyForm)

    const [isSearching, setIsSearching] = useState(false)
    const [isSaving, setIsSaving] = useState(false)
    const [isDeleting, setIsDeleting] = useState(false)

    const [error, setError] = useState('')
    const [success, setSuccess] = useState('')

    const clearMessages = () => {
        setError('')
        setSuccess('')
    }

    const handleUserTypeChange = (type) => {
        setUserType(type)
        setSearchEmail('')
        setSearchResult(null)
        setShowForm(false)
        setEditingUser(null)
        setFormData(emptyForm)
        clearMessages()
    }

    const handleFormChange = (event) => {
        const { name, value, type, checked } = event.target

        setFormData((previous) => ({
            ...previous,
            [name]: type === 'checkbox' ? checked : value,
        }))

        clearMessages()
    }

    // =========================
    // SEARCH
    // =========================

    const handleSearch = async (event) => {
        event.preventDefault()

        if (!searchEmail.trim()) {
            setError('Please enter an email address.')
            return
        }

        try {
            setIsSearching(true)
            clearMessages()
            setSearchResult(null)

            const result =
                userType === 'admin'
                    ? await adminService.searchAdmin(
                        searchEmail.trim(),
                    )
                    : await adminService.searchManager(
                        searchEmail.trim(),
                    )

            setSearchResult(result)
        } catch (error) {
            setError(
                error.response?.data?.detail ||
                'Unable to find the user.',
            )
        } finally {
            setIsSearching(false)
        }
    }

    // =========================
    // ADD
    // =========================

    const openAddForm = () => {
        setEditingUser(null)
        setFormData(emptyForm)
        clearMessages()
        setShowForm(true)
    }

    // =========================
    // EDIT
    // =========================

    const openEditForm = () => {
        if (!searchResult) return

        setEditingUser(searchResult)

        setFormData({
            employee_code:
                searchResult.employee_code || '',
            first_name:
                searchResult.first_name || '',
            last_name:
                searchResult.last_name || '',
            email: searchResult.email || '',
            phone: searchResult.phone || '',
            password: '',
            is_active:
                searchResult.is_active ?? true,
        })

        clearMessages()
        setShowForm(true)
    }

    // =========================
    // SAVE
    // =========================

    const handleSubmit = async (event) => {
        event.preventDefault()

        // Required fields
        if (
            !formData.employee_code ||
            !formData.first_name ||
            !formData.last_name ||
            !formData.email ||
            !formData.phone
        ) {
            setError(
                'Please fill in all required fields.',
            )
            return
        }

        // Password is mandatory when creating a new user
        if (!editingUser && !formData.password) {
            setError(
                'Password is required when creating a user.',
            )
            return
        }

        // Password must be at least 8 characters
        // when a password is provided
        if (
            formData.password &&
            formData.password.length < 8
        ) {
            setError(
                'Password must be at least 8 characters long.',
            )
            return
        }

        try {
            setIsSaving(true)
            clearMessages()

            if (editingUser) {
                const data = {
                    employee_code: formData.employee_code,
                    first_name: formData.first_name,
                    last_name: formData.last_name,
                    email: formData.email,
                    phone: formData.phone,
                    is_active: formData.is_active,
                }

                // Only send password when the admin
                // actually wants to change it.
                if (formData.password.trim()) {
                    data.password = formData.password
                }

                const result =
                    userType === 'admin'
                        ? await adminService.updateAdmin(
                            editingUser.id,
                            data,
                        )
                        : await adminService.updateManager(
                            editingUser.id,
                            data,
                        )

                // FastAPI EmployeeResponse should return
                // the updated employee directly.
                setSearchResult(result)

                setSuccess(
                    `${userType === 'admin'
                        ? 'Administrator'
                        : 'Manager'} updated successfully.`,
                )
            } else {
                const data = {
                    employee_code:
                        formData.employee_code,
                    first_name: formData.first_name,
                    last_name: formData.last_name,
                    email: formData.email,
                    phone: formData.phone,
                    password: formData.password,
                }

                const result =
                    userType === 'admin'
                        ? await adminService.addAdmin(data)
                        : await adminService.addManager(data)

                setSearchResult(
                    result?.user || result || null,
                )

                setSuccess(
                    `${userType === 'admin' ? 'Administrator' : 'Manager'} added successfully.`,
                )
            }

            setShowForm(false)
            setEditingUser(null)
        } catch (error) {
            setError(
                error.response?.data?.detail ||
                `Unable to ${editingUser ? 'update' : 'create'} the user.`,
            )
        } finally {
            setIsSaving(false)
        }
    }

    // =========================
    // DELETE
    // =========================

    const handleDelete = async () => {
        if (!searchResult) return

        const userName =
            `${searchResult.first_name || ''} ${searchResult.last_name || ''}`.trim()

        const confirmed = window.confirm(
            `Are you sure you want to delete ${userName || 'this user'}? This action cannot be undone.`,
        )

        if (!confirmed) return

        try {
            setIsDeleting(true)
            clearMessages()

            if (userType === 'admin') {
                await adminService.deleteAdmin(
                    searchResult.id,
                )
            } else {
                await adminService.deleteManager(
                    searchResult.id,
                )
            }

            setSearchResult(null)
            setSearchEmail('')

            setSuccess(
                `${userType === 'admin' ? 'Administrator' : 'Manager'} deleted successfully.`,
            )
        } catch (error) {
            setError(
                error.response?.data?.detail ||
                'Unable to delete the user.',
            )
        } finally {
            setIsDeleting(false)
        }
    }

    return (
        <div className="space-y-6">

            {/* Header */}
            <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
                <div>
                    <h1 className="text-2xl font-bold text-gray-900">
                        Access Control
                    </h1>

                    <p className="mt-1 text-sm text-gray-500">
                        Manage administrators and managers
                        who have access to the platform.
                    </p>
                </div>

                <button
                    type="button"
                    onClick={openAddForm}
                    className="flex items-center justify-center gap-2 rounded-lg bg-gray-950 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-gray-800"
                >
                    <Plus size={17} />
                    Add {userType === 'admin'
                        ? 'Administrator'
                        : 'Manager'}
                </button>
            </div>

            {/* Messages */}
            {error && (
                <div className="flex items-start gap-3 rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
                    <AlertTriangle
                        size={18}
                        className="mt-0.5 shrink-0"
                    />

                    <span>{error}</span>
                </div>
            )}

            {success && (
                <div className="flex items-start gap-3 rounded-lg border border-green-200 bg-green-50 px-4 py-3 text-sm text-green-700">
                    <CheckCircle
                        size={18}
                        className="mt-0.5 shrink-0"
                    />

                    <span>{success}</span>
                </div>
            )}

            {/* User type selector */}
            <div className="rounded-xl border border-gray-200 bg-white p-2 shadow-sm">
                <div className="grid grid-cols-2 gap-2">

                    <button
                        type="button"
                        onClick={() =>
                            handleUserTypeChange('admin')
                        }
                        className={`flex items-center justify-center gap-2 rounded-lg px-4 py-3 text-sm font-medium transition ${userType === 'admin'
                            ? 'bg-gray-950 text-white'
                            : 'text-gray-600 hover:bg-gray-100'
                            }`}
                    >
                        <Shield size={17} />
                        Administrators
                    </button>

                    <button
                        type="button"
                        onClick={() =>
                            handleUserTypeChange('manager')
                        }
                        className={`flex items-center justify-center gap-2 rounded-lg px-4 py-3 text-sm font-medium transition ${userType === 'manager'
                            ? 'bg-gray-950 text-white'
                            : 'text-gray-600 hover:bg-gray-100'
                            }`}
                    >
                        <UserCog size={17} />
                        Managers
                    </button>

                </div>
            </div>

            {/* Search */}
            <div className="rounded-xl border border-gray-200 bg-white p-5 shadow-sm">

                <div className="mb-4">
                    <h2 className="font-semibold text-gray-900">
                        Find {userType === 'admin'
                            ? 'Administrator'
                            : 'Manager'}
                    </h2>

                    <p className="mt-1 text-sm text-gray-500">
                        Search using the user's registered
                        email address.
                    </p>
                </div>

                <form
                    onSubmit={handleSearch}
                    className="flex flex-col gap-3 sm:flex-row"
                >
                    <div className="relative flex-1">

                        <Search
                            size={18}
                            className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400"
                        />

                        <input
                            type="email"
                            value={searchEmail}
                            onChange={(event) =>
                                setSearchEmail(
                                    event.target.value,
                                )
                            }
                            placeholder="Enter email address"
                            className="w-full rounded-lg border border-gray-300 bg-white py-3 pl-10 pr-4 text-sm outline-none transition focus:border-gray-900 focus:ring-2 focus:ring-gray-900/10"
                        />

                    </div>

                    <button
                        type="submit"
                        disabled={isSearching}
                        className="rounded-lg bg-gray-950 px-6 py-3 text-sm font-semibold text-white transition hover:bg-gray-800 disabled:cursor-not-allowed disabled:opacity-60"
                    >
                        {isSearching
                            ? 'Searching...'
                            : 'Search'}
                    </button>
                </form>

            </div>

            {/* Search result */}
            {searchResult && (
                <div className="rounded-xl border border-gray-200 bg-white shadow-sm">

                    <div className="border-b border-gray-100 px-5 py-4">
                        <h2 className="font-semibold text-gray-900">
                            Search Result
                        </h2>
                    </div>

                    <div className="flex flex-col justify-between gap-5 p-5 sm:flex-row sm:items-center">

                        <div className="flex items-center gap-4">

                            <div className="flex h-12 w-12 items-center justify-center rounded-full bg-gray-100 text-sm font-bold text-gray-700">
                                {(
                                    searchResult.first_name?.[0] ||
                                    ''
                                ).toUpperCase()}
                                {(
                                    searchResult.last_name?.[0] ||
                                    ''
                                ).toUpperCase()}
                            </div>

                            <div>
                                <h3 className="font-semibold text-gray-900">
                                    {searchResult.first_name}{' '}
                                    {searchResult.last_name}
                                </h3>

                                <div className="mt-1 flex flex-wrap items-center gap-x-3 gap-y-1 text-sm text-gray-500">
                                    <span>
                                        {searchResult.employee_code}
                                    </span>

                                    <span className="hidden sm:inline">
                                        •
                                    </span>

                                    <span>
                                        {searchResult.email}
                                    </span>
                                </div>
                            </div>

                        </div>

                        <div className="flex gap-2">

                            <button
                                type="button"
                                onClick={openEditForm}
                                className="flex items-center gap-2 rounded-lg border border-gray-300 px-4 py-2.5 text-sm font-medium text-gray-700 transition hover:bg-gray-50"
                            >
                                <Edit3 size={16} />
                                Edit
                            </button>

                            <button
                                type="button"
                                onClick={handleDelete}
                                disabled={isDeleting}
                                className="flex items-center gap-2 rounded-lg border border-red-200 px-4 py-2.5 text-sm font-medium text-red-600 transition hover:bg-red-50 disabled:cursor-not-allowed disabled:opacity-60"
                            >
                                <Trash2 size={16} />
                                {isDeleting
                                    ? 'Deleting...'
                                    : 'Delete'}
                            </button>

                        </div>

                    </div>

                    {/* Status */}
                    <div className="border-t border-gray-100 px-5 py-3">

                        <span
                            className={`inline-flex rounded-full px-2.5 py-1 text-xs font-medium ${searchResult.is_active
                                ? 'bg-green-50 text-green-700'
                                : 'bg-gray-100 text-gray-600'
                                }`}
                        >
                            {searchResult.is_active
                                ? 'Active'
                                : 'Inactive'}
                        </span>

                    </div>

                </div>
            )}

            {/* Add / Edit form */}
            {showForm && (
                <div className="rounded-xl border border-gray-200 bg-white shadow-sm">

                    <div className="flex items-center justify-between border-b border-gray-100 px-5 py-4">

                        <div>
                            <h2 className="font-semibold text-gray-900">
                                {editingUser
                                    ? 'Edit User'
                                    : `Add ${userType ===
                                        'admin'
                                        ? 'Administrator'
                                        : 'Manager'
                                    }`}
                            </h2>

                            <p className="mt-1 text-sm text-gray-500">
                                {editingUser
                                    ? "Update the user's account details."
                                    : 'Create a new platform account.'}
                            </p>
                        </div>

                        <button
                            type="button"
                            onClick={() => {
                                setShowForm(false)
                                setEditingUser(null)
                            }}
                            className="rounded-lg p-2 text-gray-400 hover:bg-gray-100 hover:text-gray-700"
                            aria-label="Close"
                        >
                            <X size={18} />
                        </button>

                    </div>

                    <form
                        onSubmit={handleSubmit}
                        className="space-y-5 p-5"
                    >

                        <div className="grid gap-5 md:grid-cols-2">

                            {/* Employee code */}
                            <div>
                                <label className="mb-2 block text-sm font-medium text-gray-700">
                                    Employee Code
                                </label>

                                <input
                                    name="employee_code"
                                    value={
                                        formData.employee_code
                                    }
                                    onChange={handleFormChange}
                                    placeholder="ADM002"
                                    className="w-full rounded-lg border border-gray-300 px-4 py-3 text-sm outline-none focus:border-gray-900 focus:ring-2 focus:ring-gray-900/10"
                                />
                            </div>

                            {/* Email */}
                            <div>
                                <label className="mb-2 block text-sm font-medium text-gray-700">
                                    Email
                                </label>

                                <input
                                    type="email"
                                    name="email"
                                    value={formData.email}
                                    onChange={handleFormChange}
                                    placeholder="user@bfsi.com"
                                    className="w-full rounded-lg border border-gray-300 px-4 py-3 text-sm outline-none focus:border-gray-900 focus:ring-2 focus:ring-gray-900/10"
                                />
                            </div>

                            {/* First name */}
                            <div>
                                <label className="mb-2 block text-sm font-medium text-gray-700">
                                    First Name
                                </label>

                                <input
                                    name="first_name"
                                    value={formData.first_name}
                                    onChange={handleFormChange}
                                    placeholder="First name"
                                    className="w-full rounded-lg border border-gray-300 px-4 py-3 text-sm outline-none focus:border-gray-900 focus:ring-2 focus:ring-gray-900/10"
                                />
                            </div>

                            {/* Last name */}
                            <div>
                                <label className="mb-2 block text-sm font-medium text-gray-700">
                                    Last Name
                                </label>

                                <input
                                    name="last_name"
                                    value={formData.last_name}
                                    onChange={handleFormChange}
                                    placeholder="Last name"
                                    className="w-full rounded-lg border border-gray-300 px-4 py-3 text-sm outline-none focus:border-gray-900 focus:ring-2 focus:ring-gray-900/10"
                                />
                            </div>

                            {/* Phone */}
                            <div>
                                <label className="mb-2 block text-sm font-medium text-gray-700">
                                    Phone
                                </label>

                                <input
                                    name="phone"
                                    value={formData.phone}
                                    onChange={handleFormChange}
                                    placeholder="9876543210"
                                    className="w-full rounded-lg border border-gray-300 px-4 py-3 text-sm outline-none focus:border-gray-900 focus:ring-2 focus:ring-gray-900/10"
                                />
                            </div>

                            {/* Password */}
                            <div>
                                <label className="mb-2 block text-sm font-medium text-gray-700">
                                    Password
                                    {editingUser && (
                                        <span className="ml-2 text-xs font-normal text-gray-400">
                                            Leave blank to keep current
                                        </span>
                                    )}
                                </label>

                                <input
                                    type="password"
                                    name="password"
                                    value={formData.password}
                                    onChange={handleFormChange}
                                    placeholder={
                                        editingUser
                                            ? 'Enter new password'
                                            : 'Enter password'
                                    }
                                    className="w-full rounded-lg border border-gray-300 px-4 py-3 text-sm outline-none focus:border-gray-900 focus:ring-2 focus:ring-gray-900/10"
                                />
                            </div>

                        </div>

                        {/* Active status */}
                        {editingUser && (
                            <label className="flex cursor-pointer items-center gap-3">

                                <input
                                    type="checkbox"
                                    name="is_active"
                                    checked={
                                        formData.is_active
                                    }
                                    onChange={handleFormChange}
                                    className="h-4 w-4 rounded border-gray-300"
                                />

                                <span className="text-sm font-medium text-gray-700">
                                    Account is active
                                </span>

                            </label>
                        )}

                        {/* Actions */}
                        <div className="flex justify-end gap-3 border-t border-gray-100 pt-5">

                            <button
                                type="button"
                                onClick={() => {
                                    setShowForm(false)
                                    setEditingUser(null)
                                }}
                                className="rounded-lg border border-gray-300 px-5 py-2.5 text-sm font-medium text-gray-700 hover:bg-gray-50"
                            >
                                Cancel
                            </button>

                            <button
                                type="submit"
                                disabled={isSaving}
                                className="rounded-lg bg-gray-950 px-5 py-2.5 text-sm font-semibold text-white hover:bg-gray-800 disabled:cursor-not-allowed disabled:opacity-60"
                            >
                                {isSaving
                                    ? 'Saving...'
                                    : editingUser
                                        ? 'Save Changes'
                                        : 'Create User'}
                            </button>

                        </div>

                    </form>

                </div>
            )}

        </div>
    )
}

export default AccessControl