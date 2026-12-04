type Options = {
  open: () => WebSocket
  message: () => void
  unavailable: () => void
  delay?: number
  limit?: number
}

export function reconnectingSocket({ open, message, unavailable, delay = 1_000, limit = 4 }: Options) {
  let socket: WebSocket | undefined
  let timer: ReturnType<typeof setTimeout> | undefined
  let attempts = 0
  let running = false

  function schedule() {
    unavailable()
    if (!running || timer !== undefined || attempts >= limit) return
    timer = setTimeout(() => {
      timer = undefined
      attempts++
      connect()
    }, delay * 2 ** attempts)
  }

  function connect() {
    try {
      const current = open()
      socket = current
      current.addEventListener('message', () => {
        if (socket !== current) return
        attempts = 0
        message()
      })
      current.addEventListener('close', () => {
        if (socket !== current) return
        socket = undefined
        schedule()
      })
      current.addEventListener('error', () => current.close())
    } catch {
      schedule()
    }
  }

  return {
    start() {
      if (running) return
      running = true
      attempts = 0
      connect()
    },
    stop() {
      running = false
      clearTimeout(timer)
      timer = undefined
      const previous = socket
      socket = undefined
      previous?.close()
    },
  }
}
