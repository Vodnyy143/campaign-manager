export type OfferStatus = 'active' | 'removed'

export interface Offer {
  keitaro_id: number
  name: string
}

export interface StreamOffer {
  id: number
  offer: Offer
  status: OfferStatus
  share: number
  is_pinned: boolean
  is_dirty: boolean
}

export interface Stream {
  id: number
  keitaro_id: number
  name: string
  position: number
  has_offers: boolean
  is_dirty: boolean
  stream_offers: StreamOffer[]
}

export interface Campaign {
  id: number
  keitaro_id: number
  name: string
  alias: string | null
  country_code: string | null
  created_at: string
  streams: Stream[]
}

export interface OfferSearch {
  keitaro_id: number
  name: string | null
}