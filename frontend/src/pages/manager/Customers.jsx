import { useState } from 'react'
import {
    AlertTriangle,
    CheckCircle,
    Edit3,
    Plus,
    Search,
    UserCog,
    Users,
    Trash2,
    X,
} from 'lucide-react'

import api from '../../services/api'

const emptyCustomerForm = {
    customer_code: '',
    first_name: '',
    last_name: '',
    email: '',
    phone: '',
    date_of_birth: '',
}

const emptyAgentForm = {
    employee_code: '',
    first_name: '',
    last_name: '',
    email: '',
    phone: '',
    password: '',
    is_active: true,
}

function Customers() {
    const [userType, setUserType] = useState('customer')

    const [searchEmail, setSearchEmail] = useState('')
    const [searchResult, setSearchResult] = useState(null)

    const [showForm, setShowForm] = useState(false)
    const [editingUser, setEditingUser] = useState(null)

    const [customerFormData, setCustomerFormData] =
        useState(emptyCustomerForm)

    const [agentFormData, setAgentFormData] =
        useState(emptyAgentForm)

    const [isSearching, setIsSearching] = useState(false)
    const [isSaving, setIsSaving] = useState(false)
    const [isDeleting, setIsDeleting] = useState(false)

    const [error, setError] = useState('')
    const [success, setSuccess] = useState('')

    // =========================
    // HELPERS
    // =========================

    const clearMessages = () => {
        setError('')
        setSuccess('')
    }

    const getEmptyForm = (type = userType) => {
        return type === 'customer'
            ? { ...emptyCustomerForm }
            : { ...emptyAgentForm }
    }

    const handleUserTypeChange = (type) => {
        setUserType(type)

        setSearchEmail('')
        setSearchResult(null)

        setShowForm(false)
        setEditingUser(null)

        setCustomerFormData({ ...emptyCustomerForm })
        setAgentFormData({ ...emptyAgentForm })

        clearMessages()
    }

    const handleCustomerFormChange = (event) => {
        const { name, value } = event.target

        setCustomerFormData((previous) => ({
            ...previous,
            [name]: value,
        }))

        clearMessages()
    }

    const handleAgentFormChange = (event) => {
        const { name, value, type, checked } = event.target

        setAgentFormData((previous) => ({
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

            let response

            if (userType === 'customer') {
                // CUSTOMER API
                response = await api.get(
                    '/manager/customers/search',
                    {
                        params: {
                            email: searchEmail.trim(),
                        },
                    },
                )
            } else {
                // HUMAN AGENT API
                response = await api.get(
                    '/manager/agents/search',
                    {
                        params: {
                            email: searchEmail.trim(),
                        },
                    },
                )
            }

            setSearchResult(
                response.data?.user ||
                response.data ||
                null,
            )
        } catch (error) {
            const detail =
                error.response?.data?.detail

            if (Array.isArray(detail)) {
                setError(
                    detail
                        .map((item) => item.msg)
                        .join(', '),
                )
            } else {
                setError(
                    detail ||
                    'Unable to find the user.',
                )
            }
        } finally {
            setIsSearching(false)
        }
    }

    // =========================
    // ADD FORM
    // =========================

    const openAddForm = () => {
        setEditingUser(null)

        if (userType === 'customer') {
            setCustomerFormData({
                ...emptyCustomerForm,
            })
        } else {
            setAgentFormData({
                ...emptyAgentForm,
            })
        }

        clearMessages()
        setShowForm(true)
    }

    // =========================
    // EDIT FORM
    // =========================

    const openEditForm = () => {
        if (!searchResult) return

        setEditingUser(searchResult)

        if (userType === 'customer') {
            setCustomerFormData({
                customer_code:
                    searchResult.customer_code || '',

                first_name:
                    searchResult.first_name || '',

                last_name:
                    searchResult.last_name || '',

                email:
                    searchResult.email || '',

                phone:
                    searchResult.phone || '',

                date_of_birth:
                    searchResult.date_of_birth || '',
            })
        } else {
            setAgentFormData({
                employee_code:
                    searchResult.employee_code || '',

                first_name:
                    searchResult.first_name || '',

                last_name:
                    searchResult.last_name || '',

                email:
                    searchResult.email || '',

                phone:
                    searchResult.phone || '',

                password: '',

                is_active:
                    searchResult.is_active ?? true,
            })
        }

        clearMessages()
        setShowForm(true)
    }

    // =========================
    // CUSTOMER VALIDATION
    // =========================

    const validateCustomerForm = () => {
        if (
            !customerFormData.customer_code.trim() ||
            !customerFormData.first_name.trim() ||
            !customerFormData.last_name.trim() ||
            !customerFormData.email.trim() ||
            !customerFormData.phone.trim()
        ) {
            setError(
                'Please fill in all required fields.',
            )

            return false
        }

        return true
    }

    // =========================
    // HUMAN AGENT VALIDATION
    // =========================

    const validateAgentForm = () => {
        if (
            !agentFormData.employee_code.trim() ||
            !agentFormData.first_name.trim() ||
            !agentFormData.last_name.trim() ||
            !agentFormData.email.trim() ||
            !agentFormData.phone.trim()
        ) {
            setError(
                'Please fill in all required fields.',
            )

            return false
        }

        // Password is required only while creating
        // a new Human Agent.
        if (
            !editingUser &&
            !agentFormData.password.trim()
        ) {
            setError(
                'Password is required when creating a Human Agent.',
            )

            return false
        }

        if (
            agentFormData.password &&
            agentFormData.password.length < 8
        ) {
            setError(
                'Password must be at least 8 characters long.',
            )

            return false
        }

        return true
    }

    // =========================
    // SAVE
    // =========================

    const handleSubmit = async (event) => {
        event.preventDefault()

        clearMessages()

        // =================================
        // CUSTOMER
        // =================================

        if (userType === 'customer') {
            if (!validateCustomerForm()) {
                return
            }

            try {
                setIsSaving(true)

                let response

                if (editingUser) {
                    // =========================
                    // UPDATE CUSTOMER
                    // =========================

                    const data = {
                        customer_code:
                            customerFormData.customer_code.trim(),

                        first_name:
                            customerFormData.first_name.trim(),

                        last_name:
                            customerFormData.last_name.trim(),

                        email:
                            customerFormData.email.trim(),

                        phone:
                            customerFormData.phone.trim(),

                        date_of_birth:
                            customerFormData.date_of_birth || null,
                    }

                    response = await api.put(
                        `/manager/customers/${editingUser.id}`,
                        data,
                    )

                    setSearchResult(
                        response.data?.user ||
                        response.data ||
                        null,
                    )

                    setSuccess(
                        'Customer updated successfully.',
                    )
                } else {
                    // =========================
                    // CREATE CUSTOMER
                    // =========================

                    const data = {
                        customer_code:
                            customerFormData.customer_code.trim(),

                        first_name:
                            customerFormData.first_name.trim(),

                        last_name:
                            customerFormData.last_name.trim(),

                        email:
                            customerFormData.email.trim(),

                        phone:
                            customerFormData.phone.trim(),

                        date_of_birth:
                            customerFormData.date_of_birth || null,
                    }

                    response = await api.post(
                        '/manager/customers',
                        data,
                    )

                    setSearchResult(
                        response.data?.user ||
                        response.data ||
                        null,
                    )

                    setSuccess(
                        'Customer added successfully.',
                    )
                }

                setShowForm(false)
                setEditingUser(null)
            } catch (error) {
                const detail =
                    error.response?.data?.detail

                if (Array.isArray(detail)) {
                    setError(
                        detail
                            .map((item) => item.msg)
                            .join(', '),
                    )
                } else {
                    setError(
                        detail ||
                        `Unable to ${editingUser
                            ? 'update'
                            : 'create'} the customer.`,
                    )
                }
            } finally {
                setIsSaving(false)
            }

            return
        }

        // =================================
        // HUMAN AGENT
        // =================================

        if (!validateAgentForm()) {
            return
        }

        try {
            setIsSaving(true)

            let response

            if (editingUser) {
                // =========================
                // UPDATE HUMAN AGENT
                // =========================

                const data = {
                    employee_code:
                        agentFormData.employee_code.trim(),

                    first_name:
                        agentFormData.first_name.trim(),

                    last_name:
                        agentFormData.last_name.trim(),

                    email:
                        agentFormData.email.trim(),

                    phone:
                        agentFormData.phone.trim(),

                    is_active:
                        agentFormData.is_active,
                }

                // Only send password if user
                // entered a new password.
                if (
                    agentFormData.password.trim()
                ) {
                    data.password =
                        agentFormData.password
                }

                response = await api.put(
                    `/manager/agents/${editingUser.id}`,
                    data,
                )

                setSearchResult(
                    response.data?.user ||
                    response.data ||
                    null,
                )

                setSuccess(
                    'Human Agent updated successfully.',
                )
            } else {
                // =========================
                // CREATE HUMAN AGENT
                // =========================

                const data = {
                    employee_code:
                        agentFormData.employee_code.trim(),

                    first_name:
                        agentFormData.first_name.trim(),

                    last_name:
                        agentFormData.last_name.trim(),

                    email:
                        agentFormData.email.trim(),

                    phone:
                        agentFormData.phone.trim(),

                    password:
                        agentFormData.password,
                }

                response = await api.post(
                    '/manager/agents',
                    data,
                )

                setSearchResult(
                    response.data?.user ||
                    response.data ||
                    null,
                )

                setSuccess(
                    'Human Agent added successfully.',
                )
            }

            setShowForm(false)
            setEditingUser(null)
        } catch (error) {
            const status =
                error.response?.status

            const detail =
                error.response?.data?.detail

            /*
             * IMPORTANT:
             *
             * Do not modify the Customer functionality
             * when handling Human Agent conflicts.
             *
             * If the backend returns HTTP 409, show
             * the exact backend message.
             */
            if (status === 409) {
                if (Array.isArray(detail)) {
                    setError(
                        detail
                            .map((item) => item.msg)
                            .join(', '),
                    )
                } else {
                    setError(
                        detail ||
                        'Human Agent already exists. Please use a different employee code or email address.',
                    )
                }
            } else if (Array.isArray(detail)) {
                setError(
                    detail
                        .map((item) => item.msg)
                        .join(', '),
                )
            } else {
                setError(
                    detail ||
                    `Unable to ${editingUser
                        ? 'update'
                        : 'create'} the Human Agent.`,
                )
            }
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

        if (!confirmed) {
            return
        }

        try {
            setIsDeleting(true)

            clearMessages()

            if (userType === 'customer') {
                // =========================
                // DELETE CUSTOMER
                // =========================

                await api.delete(
                    `/manager/customers/${searchResult.id}`,
                )

                setSearchResult(null)
                setSearchEmail('')

                setSuccess(
                    'Customer deleted successfully.',
                )
            } else {
                // =========================
                // DELETE HUMAN AGENT
                // =========================

                await api.delete(
                    `/manager/agents/${searchResult.id}`,
                )

                setSearchResult(null)
                setSearchEmail('')

                setSuccess(
                    'Human Agent deleted successfully.',
                )
            }
        } catch (error) {
            const detail =
                error.response?.data?.detail

            if (Array.isArray(detail)) {
                setError(
                    detail
                        .map((item) => item.msg)
                        .join(', '),
                )
            } else {
                setError(
                    detail ||
                    `Unable to delete the ${userType === 'customer'
                        ? 'customer'
                        : 'Human Agent'}.`,
                )
            }
        } finally {
            setIsDeleting(false)
        }
    }

    // =========================
    // CLOSE FORM
    // =========================

    const closeForm = () => {
        setShowForm(false)
        setEditingUser(null)

        setCustomerFormData({
            ...emptyCustomerForm,
        })

        setAgentFormData({
            ...emptyAgentForm,
        })

        clearMessages()
    }

    // =========================
    // CURRENT FORM DATA
    // =========================

    const isCustomer = userType === 'customer'

    return (
        <div className="space-y-6">

            {/* =========================
                HEADER
            ========================= */}

            <div className="flex flex-col justify-between gap-4 sm:flex-row sm:items-center">

                <div>
                    <h1 className="text-2xl font-bold text-gray-900">
                        Access Control
                    </h1>

                    <p className="mt-1 text-sm text-gray-500">
                        Manage customers and human agents
                        who have access to the platform.
                    </p>
                </div>

                <button
                    type="button"
                    onClick={openAddForm}
                    className="flex items-center justify-center gap-2 rounded-lg bg-gray-950 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-gray-800"
                >
                    <Plus size={17} />

                    Add{' '}

                    {isCustomer
                        ? 'Customer'
                        : 'Human Agent'}
                </button>

            </div>

            {/* =========================
                MESSAGES
            ========================= */}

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

            {/* =========================
                USER TYPE SELECTOR
            ========================= */}

            <div className="rounded-xl border border-gray-200 bg-white p-2 shadow-sm">

                <div className="grid grid-cols-2 gap-2">

                    {/* CUSTOMERS */}

                    <button
                        type="button"
                        onClick={() =>
                            handleUserTypeChange(
                                'customer',
                            )
                        }
                        className={`flex items-center justify-center gap-2 rounded-lg px-4 py-3 text-sm font-medium transition ${isCustomer
                            ? 'bg-gray-950 text-white'
                            : 'text-gray-600 hover:bg-gray-100'
                            }`}
                    >
                        <Users size={17} />

                        Customers
                    </button>

                    {/* HUMAN AGENTS */}

                    <button
                        type="button"
                        onClick={() =>
                            handleUserTypeChange(
                                'agent',
                            )
                        }
                        className={`flex items-center justify-center gap-2 rounded-lg px-4 py-3 text-sm font-medium transition ${!isCustomer
                            ? 'bg-gray-950 text-white'
                            : 'text-gray-600 hover:bg-gray-100'
                            }`}
                    >
                        <UserCog size={17} />

                        Human Agents
                    </button>

                </div>

            </div>

            {/* =========================
                SEARCH
            ========================= */}

            <div className="rounded-xl border border-gray-200 bg-white p-5 shadow-sm">

                <div className="mb-4">

                    <h2 className="font-semibold text-gray-900">
                        Find{' '}
                        {isCustomer
                            ? 'Customer'
                            : 'Human Agent'}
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

            {/* =========================
                SEARCH RESULT
            ========================= */}

            {searchResult && (
                <div className="rounded-xl border border-gray-200 bg-white shadow-sm">

                    <div className="border-b border-gray-100 px-5 py-4">

                        <h2 className="font-semibold text-gray-900">
                            Search Result
                        </h2>

                    </div>

                    <div className="flex flex-col justify-between gap-5 p-5 sm:flex-row sm:items-center">

                        <div className="flex items-center gap-4">

                            {/* Avatar */}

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
                                        {isCustomer
                                            ? searchResult.customer_code
                                            : searchResult.employee_code}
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

                        {/* ACTIONS */}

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

                    {/* STATUS */}

                    <div className="border-t border-gray-100 px-5 py-3">

                        {typeof searchResult.is_active !==
                            'undefined' && (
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
                            )}

                    </div>

                </div>
            )}

            {/* =========================
                ADD / EDIT FORM
            ========================= */}

            {showForm && (
                <div className="rounded-xl border border-gray-200 bg-white shadow-sm">

                    {/* FORM HEADER */}

                    <div className="flex items-center justify-between border-b border-gray-100 px-5 py-4">

                        <div>

                            <h2 className="font-semibold text-gray-900">

                                {editingUser
                                    ? `Edit ${isCustomer
                                        ? 'Customer'
                                        : 'Human Agent'}`
                                    : `Add ${isCustomer
                                        ? 'Customer'
                                        : 'Human Agent'}`}

                            </h2>

                            <p className="mt-1 text-sm text-gray-500">

                                {editingUser
                                    ? "Update the user's account details."
                                    : 'Create a new platform account.'}

                            </p>

                        </div>

                        <button
                            type="button"
                            onClick={closeForm}
                            className="rounded-lg p-2 text-gray-400 hover:bg-gray-100 hover:text-gray-700"
                            aria-label="Close"
                        >
                            <X size={18} />
                        </button>

                    </div>

                    {/* FORM */}

                    <form
                        onSubmit={handleSubmit}
                        className="space-y-5 p-5"
                    >

                        <div className="grid gap-5 md:grid-cols-2">

                            {/* =========================
                                CUSTOMER CODE
                            ========================= */}

                            {isCustomer ? (
                                <div>

                                    <label className="mb-2 block text-sm font-medium text-gray-700">
                                        Customer Code
                                    </label>

                                    <input
                                        name="customer_code"
                                        value={
                                            customerFormData.customer_code
                                        }
                                        onChange={
                                            handleCustomerFormChange
                                        }
                                        placeholder="CUS001"
                                        className="w-full rounded-lg border border-gray-300 px-4 py-3 text-sm outline-none focus:border-gray-900 focus:ring-2 focus:ring-gray-900/10"
                                    />

                                </div>
                            ) : (
                                <div>

                                    <label className="mb-2 block text-sm font-medium text-gray-700">
                                        Employee Code
                                    </label>

                                    <input
                                        name="employee_code"
                                        value={
                                            agentFormData.employee_code
                                        }
                                        onChange={
                                            handleAgentFormChange
                                        }
                                        placeholder="EMP001"
                                        className="w-full rounded-lg border border-gray-300 px-4 py-3 text-sm outline-none focus:border-gray-900 focus:ring-2 focus:ring-gray-900/10"
                                    />

                                </div>
                            )}

                            {/* EMAIL */}

                            <div>

                                <label className="mb-2 block text-sm font-medium text-gray-700">
                                    Email
                                </label>

                                <input
                                    type="email"
                                    name="email"
                                    value={
                                        isCustomer
                                            ? customerFormData.email
                                            : agentFormData.email
                                    }
                                    onChange={
                                        isCustomer
                                            ? handleCustomerFormChange
                                            : handleAgentFormChange
                                    }
                                    placeholder="user@bfsi.com"
                                    className="w-full rounded-lg border border-gray-300 px-4 py-3 text-sm outline-none focus:border-gray-900 focus:ring-2 focus:ring-gray-900/10"
                                />

                            </div>

                            {/* FIRST NAME */}

                            <div>

                                <label className="mb-2 block text-sm font-medium text-gray-700">
                                    First Name
                                </label>

                                <input
                                    name="first_name"
                                    value={
                                        isCustomer
                                            ? customerFormData.first_name
                                            : agentFormData.first_name
                                    }
                                    onChange={
                                        isCustomer
                                            ? handleCustomerFormChange
                                            : handleAgentFormChange
                                    }
                                    placeholder="First name"
                                    className="w-full rounded-lg border border-gray-300 px-4 py-3 text-sm outline-none focus:border-gray-900 focus:ring-2 focus:ring-gray-900/10"
                                />

                            </div>

                            {/* LAST NAME */}

                            <div>

                                <label className="mb-2 block text-sm font-medium text-gray-700">
                                    Last Name
                                </label>

                                <input
                                    name="last_name"
                                    value={
                                        isCustomer
                                            ? customerFormData.last_name
                                            : agentFormData.last_name
                                    }
                                    onChange={
                                        isCustomer
                                            ? handleCustomerFormChange
                                            : handleAgentFormChange
                                    }
                                    placeholder="Last name"
                                    className="w-full rounded-lg border border-gray-300 px-4 py-3 text-sm outline-none focus:border-gray-900 focus:ring-2 focus:ring-gray-900/10"
                                />

                            </div>

                            {/* PHONE */}

                            <div>

                                <label className="mb-2 block text-sm font-medium text-gray-700">
                                    Phone
                                </label>

                                <input
                                    name="phone"
                                    value={
                                        isCustomer
                                            ? customerFormData.phone
                                            : agentFormData.phone
                                    }
                                    onChange={
                                        isCustomer
                                            ? handleCustomerFormChange
                                            : handleAgentFormChange
                                    }
                                    placeholder="9876543210"
                                    className="w-full rounded-lg border border-gray-300 px-4 py-3 text-sm outline-none focus:border-gray-900 focus:ring-2 focus:ring-gray-900/10"
                                />

                            </div>

                            {/* =========================
                                CUSTOMER DOB
                            ========================= */}

                            {isCustomer ? (
                                <div>

                                    <label className="mb-2 block text-sm font-medium text-gray-700">
                                        Date of Birth
                                    </label>

                                    <input
                                        type="date"
                                        name="date_of_birth"
                                        value={
                                            customerFormData.date_of_birth
                                        }
                                        onChange={
                                            handleCustomerFormChange
                                        }
                                        className="w-full rounded-lg border border-gray-300 px-4 py-3 text-sm outline-none focus:border-gray-900 focus:ring-2 focus:ring-gray-900/10"
                                    />

                                </div>
                            ) : (
                                /* =========================
                                   HUMAN AGENT PASSWORD
                                ========================= */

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
                                        value={
                                            agentFormData.password
                                        }
                                        onChange={
                                            handleAgentFormChange
                                        }
                                        placeholder={
                                            editingUser
                                                ? 'Enter new password'
                                                : 'Enter password'
                                        }
                                        className="w-full rounded-lg border border-gray-300 px-4 py-3 text-sm outline-none focus:border-gray-900 focus:ring-2 focus:ring-gray-900/10"
                                    />

                                </div>
                            )}

                        </div>

                        {/* =========================
                            HUMAN AGENT ACTIVE STATUS
                        ========================= */}

                        {!isCustomer &&
                            editingUser && (
                                <label className="flex cursor-pointer items-center gap-3">

                                    <input
                                        type="checkbox"
                                        name="is_active"
                                        checked={
                                            agentFormData.is_active
                                        }
                                        onChange={
                                            handleAgentFormChange
                                        }
                                        className="h-4 w-4 rounded border-gray-300"
                                    />

                                    <span className="text-sm font-medium text-gray-700">
                                        Account is active
                                    </span>

                                </label>
                            )}

                        {/* =========================
                            ACTIONS
                        ========================= */}

                        <div className="flex justify-end gap-3 border-t border-gray-100 pt-5">

                            <button
                                type="button"
                                onClick={closeForm}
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
                                        : isCustomer
                                            ? 'Create Customer'
                                            : 'Create Human Agent'}
                            </button>

                        </div>

                    </form>

                </div>
            )}

        </div>
    )
}

export default Customers