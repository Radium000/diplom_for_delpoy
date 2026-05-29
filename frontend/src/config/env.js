const rawTimeout = Number(import.meta.env.VITE_API_TIMEOUT_MS)

export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api'
export const API_TIMEOUT_MS = Number.isFinite(rawTimeout) ? rawTimeout : 30000
