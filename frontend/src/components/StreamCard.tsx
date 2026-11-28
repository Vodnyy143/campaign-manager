import { useState } from 'react'
import { api } from '../api'
import type { Stream } from '../types'
import OfferPicker from './OfferPicker'

interface Props {
  stream: Stream
  onChange: (stream: Stream) => void
  onError: (message: string | null) => void
}

export default function StreamCard({ stream, onChange, onError }: Props) {
  const [busy, setBusy] = useState(false)

  const run = async (action: () => Promise<Stream>) => {
    onError(null)
    setBusy(true)
    try {
      onChange(await action())
    } catch (err) {
      onError(err instanceof Error ? err.message : 'Что-то пошло не так')
    } finally {
      setBusy(false)
    }
  }

  const total = stream.stream_offers
    .filter((so) => so.status === 'active')
    .reduce((sum, so) => sum + so.share, 0)

  if (!stream.has_offers) {
    return (
      <div className="card stream plain">
        <div className="stream-head">
          <h3>{stream.name}</h3>
          <span className="muted">#{stream.keitaro_id} · поток без офферов</span>
        </div>
      </div>
    )
  }

  return (
    <div className={stream.is_dirty ? 'card stream dirty' : 'card stream'}>
      <div className="stream-head">
        <h3>{stream.name}</h3>
        <span className="muted">
          #{stream.keitaro_id} · сумма долей {total}%
          {stream.is_dirty && ' · не опубликовано'}
        </span>
      </div>

      <table className="offers">
        <thead>
          <tr>
            <th>Оффер</th>
            <th>Доля</th>
            <th />
          </tr>
        </thead>
        <tbody>
          {stream.stream_offers.map((so) => {
            const removed = so.status === 'removed'
            return (
              <tr key={so.id} className={removed ? 'removed' : ''}>
                <td>
                  <b>{so.offer.keitaro_id}</b> {so.offer.name}
                </td>
                <td className="share">
                  {so.share}%{so.is_pinned && ' 📌'}
                </td>
                <td className="actions">
                  {removed ? (
                    <button
                      className="btn"
                      disabled={busy}
                      onClick={() => run(() => api.bringBack(stream.id, so.id))}
                    >
                      Bring back
                    </button>
                  ) : (
                    <>
                      <button
                        className="btn"
                        disabled={busy}
                        onClick={() => run(() => api.togglePin(stream.id, so.id))}
                      >
                        {so.is_pinned ? 'Unpin' : 'Pin'}
                      </button>
                      <button
                        className="btn danger"
                        disabled={busy}
                        onClick={() => run(() => api.removeOffer(stream.id, so.id))}
                      >
                        Remove
                      </button>
                    </>
                  )}
                </td>
              </tr>
            )
          })}
        </tbody>
      </table>

      <OfferPicker
        disabled={busy}
        onAdd={(offerId) => run(() => api.addOffer(stream.id, offerId))}
      />

      <div className="stream-footer">
        <button
          className="btn primary"
          disabled={busy || !stream.is_dirty}
          onClick={() => run(() => api.push(stream.id))}
        >
          Push to KT
        </button>
        <button
          className="btn"
          disabled={busy || !stream.is_dirty}
          onClick={() => run(() => api.cancel(stream.id))}
        >
          Cancel
        </button>
      </div>
    </div>
  )
}