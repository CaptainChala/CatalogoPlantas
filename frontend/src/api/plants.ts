import { queryOptions } from '@tanstack/react-query'

export type PlantPhoto = { id: number; image: string }

export type Plant = {
  id: number
  name: string
  description: string
  care: string
  price: number
  is_available: boolean
  photos: PlantPhoto[]
}

type Page<T> = { count: number; next: string | null; previous: string | null; results: T[] }

async function getJson<T>(url: string): Promise<T> {
  const res = await fetch(url)
  if (!res.ok) throw new Error(`${res.status} al pedir ${url}`)
  return res.json() as Promise<T>
}

// Fábrica de queries: la key y el fetch viven juntos, nadie escribe la key a mano.
export const plantQueries = {
  all: () => ['plants'] as const,
  list: () =>
    queryOptions({
      queryKey: [...plantQueries.all(), 'list'],
      // shortcut: solo trae la página 1 (24 plantas); usar useInfiniteQuery cuando haya más.
      queryFn: () => getJson<Page<Plant>>('/api/plants/'),
    }),
}
