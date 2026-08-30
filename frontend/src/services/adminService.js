import api from './api'

const adminService = {
    // =========================
    // ADMIN APIs
    // =========================

    async addAdmin(data) {
        const response = await api.post(
            '/admin/admins',
            data,
        )

        return response.data
    },

    async searchAdmin(email) {
        const response = await api.get(
            '/admin/admins/search',
            {
                params: { email },
            },
        )

        return response.data
    },

    async updateAdmin(employeeId, data) {
        const response = await api.put(
            `/admin/admins/${employeeId}`,
            data,
        )

        return response.data
    },

    async deleteAdmin(employeeId) {
        const response = await api.delete(
            `/admin/admins/${employeeId}`,
        )

        return response.data
    },

    // =========================
    // MANAGER APIs
    // =========================

    async addManager(data) {
        const response = await api.post(
            '/admin/managers',
            data,
        )

        return response.data
    },

    async searchManager(email) {
        const response = await api.get(
            '/admin/managers/search',
            {
                params: { email },
            },
        )

        return response.data
    },

    async updateManager(employeeId, data) {
        const response = await api.put(
            `/admin/managers/${employeeId}`,
            data,
        )

        return response.data
    },

    async deleteManager(employeeId) {
        const response = await api.delete(
            `/admin/managers/${employeeId}`,
        )

        return response.data
    },
}

export default adminService