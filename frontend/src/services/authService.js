import api from './api'

const authService = {
    async login(credentials) {
        const response = await api.post(
            '/auth/login',
            credentials,
        )

        const {
            access_token,
            token_type,
            user,
        } = response.data

        localStorage.setItem(
            'access_token',
            access_token,
        )

        localStorage.setItem(
            'token_type',
            token_type,
        )

        localStorage.setItem(
            'user',
            JSON.stringify(user),
        )

        return response.data
    },

    async logout() {
        try {
            await api.post('/auth/logout')
        } finally {
            localStorage.removeItem('access_token')
            localStorage.removeItem('token_type')
            localStorage.removeItem('user')
        }
    },

    async getCurrentUser() {
        const response = await api.get('/auth/me')

        return response.data
    },

    loginWithGoogle() {
        const baseURL = import.meta.env.VITE_API_BASE_URL

        window.location.href =
            `${baseURL}/auth/google/login`
    },
}

export default authService