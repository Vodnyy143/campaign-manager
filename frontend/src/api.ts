import type { Campaign, OfferSearch, Stream } from './types'

async function request<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(url, {
    headers: { 'Content-Type': 'application/json' },
    ...init,
  })

  if (!res.ok) {
    let message = `Ошибка ${res.status}`
    try {
      const data = await res.json()
      if (typeof data.detail === 'string') {
        message = data.detail
      } else if (Array.isArray(data.detail)) {
        message = data.detail.map((e: { msg: string }) => e.msg).join('; ')
      }
    } catch {
      /* тело не JSON, оставляем общий текст */
    }
    throw new Error(message)
  }

  return res.json() as Promise<T>
}

export const api = {
  listCampaigns: () => request<Campaign[]>('/api/campaigns'),

  getCampaign: (keitaroId: number) =>
    request<Campaign>(`/api/campaigns/${keitaroId}`),

  fetchStreams: (keitaroId: number) =>
    request<Campaign>(`/api/campaigns/${keitaroId}/fetch`, { method: 'POST' }),

  createCampaign: (body: { name: string; country_code: string; offer_id: number }) =>
    request<Campaign>('/api/campaigns', {
      method: 'POST',
      body: JSON.stringify(body),
    }),

  searchOffers: (q: string) =>
    request<OfferSearch[]>(`/api/offers?q=${encodeURIComponent(q)}&limit=10`),

  addOffer: (streamId: number, offerId: number) =>
    request<Stream>(`/api/streams/${streamId}/offers`, {
      method: 'POST',
      body: JSON.stringify({ offer_id: offerId }),
    }),

  removeOffer: (streamId: number, streamOfferId: number) =>
    request<Stream>(`/api/streams/${streamId}/offers/${streamOfferId}`, {
      method: 'DELETE',
    }),

  bringBack: (streamId: number, streamOfferId: number) =>
    request<Stream>(`/api/streams/${streamId}/offers/${streamOfferId}/bring-back`, {
      method: 'POST',
    }),

  togglePin: (streamId: number, streamOfferId: number) =>
    request<Stream>(`/api/streams/${streamId}/offers/${streamOfferId}/pin`, {
      method: 'POST',
    }),

  push: (streamId: number) =>
    request<Stream>(`/api/streams/${streamId}/push`, { method: 'POST' }),

  cancel: (streamId: number) =>
    request<Stream>(`/api/streams/${streamId}/cancel`, { method: 'POST' }),
}