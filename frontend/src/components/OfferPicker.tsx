import { useEffect, useState } from 'react'
import { api } from '../api'
import type { OfferSearch } from '../types'

interface Props {
  disabled?: boolean
  onAdd: (offerId: number) => void
}

export default function OfferPicker({ disabled, onAdd }: Props) {
  const [q, setQ] = useState('')
  const [results, setResults] = useState<OfferSearch[]>([])
  const [selected, setSelected] = useState<OfferSearch | null>(null)

  useEffect(() => {
    if (selected || !q.trim()) return
    let cancelled = false
    const timer = setTimeout(() => {
      api
        .searchOffers(q.trim())
        .then((r) => {
          if (!cancelled) setResults(r)
        })
        .catch(() => {
          if (!cancelled) setResults([])
        })
    }, 300)
    return () => {
      cancelled = true
      clearTimeout(timer)
    }
  }, [q, selected])

  const visible = !selected && q.trim() ? results : []
  const typedId = /^\d+$/.test(q.trim()) ? Number(q.trim()) : null
  const offerId = selected?.keitaro_id ?? typedId

  const pick = (o: OfferSearch) => {
    setSelected(o)
    setQ(`[${o.keitaro_id}] ${o.name ?? ''}`)
    setResults([])
  }

  const add = () => {
    if (offerId === null) return
    onAdd(offerId)
    setQ('')
    setSelected(null)
    setResults([])
  }

  return (
    <div className="picker">
      <div className="picker-row">
        <input
          value={q}
          onChange={(e) => {
            setQ(e.target.value)
            setSelected(null)
          }}
          placeholder="ID или название оффера"
          disabled={disabled}
        />
        <button
          className="btn primary"
          onClick={add}
          disabled={disabled || offerId === null}
        >
          Добавить
        </button>
      </div>

      {visible.length > 0 && (
        <ul className="picker-list">
          {visible.map((o) => (
            <li key={o.keitaro_id} onClick={() => pick(o)}>
              <b>{o.keitaro_id}</b> {o.name}
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}