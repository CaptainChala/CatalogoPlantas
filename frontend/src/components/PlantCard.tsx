import type { Plant } from '../api/plants'
import { formatCLP, whatsappLink } from '../lib/format'

type Props = { plant: Plant; whatsappNumber: string }

export function PlantCard({ plant, whatsappNumber }: Props) {
  const cover = plant.photos[0]
  return (
    <article className="card">
      {cover ? (
        <img src={cover.image} alt={plant.name} loading="lazy" />
      ) : (
        <div className="no-photo" aria-hidden="true">🌱</div>
      )}
      <div className="card-body">
        <h2>{plant.name}</h2>
        <p className="price">{formatCLP(plant.price)}</p>
        {plant.description && <p>{plant.description}</p>}
        {plant.is_available ? (
          <a className="button" href={whatsappLink(whatsappNumber, plant.name)} target="_blank" rel="noreferrer">
            Consultar por WhatsApp
          </a>
        ) : (
          <p className="sold-out">Agotada</p>
        )}
      </div>
    </article>
  )
}
