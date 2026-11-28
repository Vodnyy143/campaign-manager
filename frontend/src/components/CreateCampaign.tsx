import { useState } from 'react'
import type { FormEvent } from 'react'
import { api } from '../api'

interface Props {
  onCreated: (keitaroId: number) => void
}

export default function CreateCampaign({ onCreated }: Props) {
  const [name, setName] = useState('')
  const [country, setCountry] = useState('')
  const [offerId, setOfferId] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const submit = async (e: FormEvent) => {
    e.preventDefault()
    setError(null)
    setBusy(true)
    try {
      const campaign = await api.createCampaign({
        name: name.trim(),
        country_code: country.trim().toUpperCase(),
        offer_id: Number(offerId),
      })
      onCreated(campaign.keitaro_id)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Не удалось создать кампанию')
    } finally {
      setBusy(false)
    }
  }

  return (
    <form className="card form" onSubmit={submit}>
      <h2>Новая кампания</h2>

      <label>
        Название
        <input
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder="Test campaign"
          required
        />
      </label>

      <label>
        Гео-код страны
        <input
          value={country}
          onChange={(e) => setCountry(e.target.value)}
          placeholder="AU"
          maxLength={2}
          required
        />
      </label>

      <label>
        ID оффера
        <input
          type="number"
          min={1}
          value={offerId}
          onChange={(e) => setOfferId(e.target.value)}
          placeholder="18001"
          required
        />
      </label>

      {error && <div className="error">{error}</div>}

      <button className="btn primary" disabled={busy}>
        {busy ? 'Создаю…' : 'Создать'}
      </button>
    </form>
  )
}