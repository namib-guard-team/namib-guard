export const demoToken = 'explorer-demo-token'
export const supervisorDemoToken = 'supervisor-demo-token'
export const baseUrl = import.meta.env.VITE_API_URL || window.location.origin

export class ApiError extends Error {
  constructor(public readonly kind: 'network' | 'timeout' | 'http' | 'format', message: string, public readonly status?: number) {
    super(message)
  }
}

export function errorMessage(error: unknown) {
  return error instanceof ApiError ? error.message : 'L’opération n’a pas pu être confirmée.'
}

export async function request<T>(path: string, token: string, options: {
  signal?: AbortSignal; method?: 'GET' | 'POST' | 'PATCH'; payload?: object; timeout?: number; transport?: typeof fetch
} = {}): Promise<T> {
  const timeout = AbortSignal.timeout(options.timeout ?? 8_000)
  const signal = options.signal ? AbortSignal.any([options.signal, timeout]) : timeout
  let response: Response
  try {
    response = await (options.transport ?? fetch)(new URL('/api/v1' + path, baseUrl), {
      method: options.method ?? 'GET', signal,
      headers: { Authorization: 'Bearer ' + token, ...(options.payload ? { 'Content-Type': 'application/json' } : {}) },
      body: options.payload ? JSON.stringify(options.payload) : undefined,
    })
  } catch (error) {
    if (options.signal?.aborted) throw error
    if (timeout.aborted) throw new ApiError('timeout', 'Délai de réponse dépassé.')
    throw new ApiError('network', 'Connexion à l’API indisponible.')
  }
  if (!response.ok) {
    const message = {
      401: 'Authentification requise.', 403: 'Action non autorisée pour ce rôle.',
      409: 'État modifié sur le serveur. Actualisez les données.',
      422: 'Les données saisies sont refusées.', 429: 'Trop de demandes. Patientez avant une nouvelle action.',
    }[response.status] ?? 'API indisponible (HTTP ' + response.status + ').'
    throw new ApiError('http', message, response.status)
  }
  try {
    return await response.json() as T
  } catch (error) {
    if (options.signal?.aborted) throw error
    if (timeout.aborted) throw new ApiError('timeout', 'Délai de réponse dépassé.')
    throw new ApiError('format', 'Réponse de l’API illisible.')
  }
}
