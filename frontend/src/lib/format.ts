const clp = new Intl.NumberFormat('es-CL', { style: 'currency', currency: 'CLP' })

export const formatCLP = (amount: number) => clp.format(amount)

export function whatsappLink(phone: string, plantName: string): string {
  const text = `Hola! Me interesa la planta "${plantName}". ¿Está disponible?`
  return `https://wa.me/${phone}?text=${encodeURIComponent(text)}`
}
