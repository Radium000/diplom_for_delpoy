import axios from 'axios'

export const API_ERROR_KIND = Object.freeze({
  AUTH: 'auth',
  FORBIDDEN: 'forbidden',
  VALIDATION: 'validation',
  SERVER: 'server',
  NETWORK: 'network',
  UNKNOWN: 'unknown',
})

function firstStringValue(value) {
  if (typeof value === 'string') {
    return value
  }

  if (Array.isArray(value) && value.length > 0) {
    return firstStringValue(value[0])
  }

  if (value && typeof value === 'object') {
    const first = Object.values(value)[0]
    return firstStringValue(first)
  }

  return null
}

function inferKind(status, hasResponse) {
  if (!hasResponse) {
    return API_ERROR_KIND.NETWORK
  }

  if (status === 401) {
    return API_ERROR_KIND.AUTH
  }

  if (status === 403) {
    return API_ERROR_KIND.FORBIDDEN
  }

  if (status === 400) {
    return API_ERROR_KIND.VALIDATION
  }

  if (typeof status === 'number' && status >= 500) {
    return API_ERROR_KIND.SERVER
  }

  return API_ERROR_KIND.UNKNOWN
}

function fallbackMessage(kind) {
  const messages = {
    [API_ERROR_KIND.AUTH]: 'Требуется авторизация.',
    [API_ERROR_KIND.FORBIDDEN]: 'Недостаточно прав для выполнения действия.',
    [API_ERROR_KIND.VALIDATION]: 'Проверьте корректность введенных данных.',
    [API_ERROR_KIND.SERVER]: 'Ошибка сервера. Попробуйте позже.',
    [API_ERROR_KIND.NETWORK]: 'Сервер недоступен. Проверьте подключение.',
    [API_ERROR_KIND.UNKNOWN]: 'Не удалось выполнить запрос.',
  }

  return messages[kind]
}

export function normalizeApiError(error) {
  if (!axios.isAxiosError(error)) {
    return {
      kind: API_ERROR_KIND.UNKNOWN,
      status: null,
      message: 'Неизвестная ошибка клиента.',
      details: null,
      fields: null,
      original: error,
    }
  }

  const hasResponse = Boolean(error.response)
  const status = error.response?.status ?? null
  const details = error.response?.data ?? null
  const kind = inferKind(status, hasResponse)

  const explicitMessage =
    firstStringValue(details?.detail) ||
    firstStringValue(details?.message) ||
    firstStringValue(details?.non_field_errors) ||
    firstStringValue(details)

  const fields =
    details?.fields && typeof details.fields === 'object' && !Array.isArray(details.fields)
      ? details.fields
      : details && typeof details === 'object' && !Array.isArray(details)
        ? Object.fromEntries(
          Object.entries(details).filter(([key]) => !['code', 'detail', 'message'].includes(key)),
        )
        : null

  return {
    kind,
    status,
    message: explicitMessage || fallbackMessage(kind),
    details,
    fields,
    original: error,
  }
}
