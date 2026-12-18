import { expect, test } from 'vitest'
import { formatCLP, whatsappLink } from './format'

test('formatea pesos chilenos sin decimales', () => {
  expect(formatCLP(15000).replace(/\s/g, ' ')).toBe('$15.000')
})

test('el link de WhatsApp escapa el nombre de la planta', () => {
  const url = new URL(whatsappLink('56912345678', 'Monstera & Pothos'))
  expect(url.origin + url.pathname).toBe('https://wa.me/56912345678')
  expect(url.searchParams.get('text')).toContain('"Monstera & Pothos"')
})
