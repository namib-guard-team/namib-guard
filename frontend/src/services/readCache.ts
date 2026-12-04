export type Cached<T> = { value: T; savedAt: number }

function openCache(): Promise<IDBDatabase> {
  return new Promise((resolve, reject) => {
    const request = indexedDB.open('namib-guard-consultation', 1)
    request.onupgradeneeded = () => request.result.createObjectStore('snapshots')
    request.onsuccess = () => resolve(request.result)
    request.onerror = () => reject(request.error)
  })
}

async function transaction<T>(
  mode: IDBTransactionMode, action: (store: IDBObjectStore) => IDBRequest<T>,
): Promise<T> {
  const db = await openCache()
  try {
    return await new Promise<T>((resolve, reject) => {
      const tx = db.transaction('snapshots', mode)
      const request = action(tx.objectStore('snapshots'))
      tx.oncomplete = () => resolve(request.result)
      tx.onabort = () => reject(tx.error)
    })
  } finally {
    db.close()
  }
}

export async function readCache<T>(key: string) {
  try {
    return await transaction('readonly', store => store.get(key)) as Cached<T> | undefined
  } catch {
    return undefined
  }
}

export async function saveCache<T>(key: string, value: T, savedAt = Date.now()) {
  try {
    await transaction('readwrite', store => store.put({ value, savedAt }, key))
  } catch {
    // Une restriction de stockage ne bloque pas la consultation en ligne.
  }
}
