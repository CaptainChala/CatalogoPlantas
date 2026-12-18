import { useQuery } from '@tanstack/react-query'
import { plantQueries } from './api/plants'
import { PlantCard } from './components/PlantCard'

const WHATSAPP_NUMBER = import.meta.env.VITE_WHATSAPP_NUMBER as string

export default function App() {
  const { data, isPending, isError, refetch } = useQuery(plantQueries.list())

  return (
    <main>
      <h1>Catálogo de plantas</h1>
      {isPending && <p role="status">Cargando plantas…</p>}
      {isError && (
        <p role="alert">
          No pudimos cargar el catálogo. <button onClick={() => refetch()}>Reintentar</button>
        </p>
      )}
      {data && data.results.length === 0 && <p>Aún no hay plantas publicadas.</p>}
      {data && (
        <section className="grid">
          {data.results.map((plant) => (
            <PlantCard key={plant.id} plant={plant} whatsappNumber={WHATSAPP_NUMBER} />
          ))}
        </section>
      )}
    </main>
  )
}
