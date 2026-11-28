import { useCallback, useEffect, useState } from 'react'
import { api } from '../api'
import type { Campaign, Stream } from '../types'
import StreamCard from './StreamCard'

interface Props {
  initialId: number | null
}

const ADMIN_URL = 'https://keitaro-for-tests.etolegko.com/admin/#!/campaign.editor/'

export default function Editor({ initialId }: Props) {
  const [known, setKnown] = useState<Campaign[]>([])
  const [idInput, setIdInput] = useState(initialId ? String(initialId) : '')
  const [campaign, setCampaign] = useState<Campaign | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const loadKnown = useCallback(() => {
    api.listCampaigns().then(setKnown).catch(() => setKnown([]))
  }, [])

  const open = useCallback(async (keitaroId: number) => {
    setError(null)
    setLoading(true)
    try {
      setCampaign(await api.getCampaign(keitaroId))
    } catch (err) {
      setCampaign(null)
      setError(err instanceof Error ? err.message : 'Не удалось загрузить кампанию')
    } finally {
      setLoading(false)
    }
  }, [])

  const fetchStreams = async () => {
    const id = Number(idInput)
    if (!id) return
    setError(null)
    setLoading(true)
    try {
      setCampaign(await api.fetchStreams(id))
      loadKnown()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Fetch Streams не удался')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadKnown()
    if (initialId) open(initialId)
  }, [initialId, loadKnown, open])

  const updateStream = (updated: Stream) => {
    setCampaign((c) =>
      c && { ...c, streams: c.streams.map((s) => (s.id === updated.id ? updated : s)) },
    )
  }

  return (
    <div>
      <div className="card toolbar">
        <input
          type="number"
          min={1}
          value={idInput}
          onChange={(e) => setIdInput(e.target.value)}
          placeholder="ID кампании в Keitaro"
        />
        <button
          className="btn"
          disabled={loading || !Number(idInput)}
          onClick={() => open(Number(idInput))}
        >
          Открыть
        </button>
        <button
          className="btn primary"
          disabled={loading || !Number(idInput)}
          onClick={fetchStreams}
        >
          Fetch Streams
        </button>

        {known.length > 0 && (
          <select
            value=""
            onChange={(e) => {
              if (!e.target.value) return
              setIdInput(e.target.value)
              open(Number(e.target.value))
            }}
          >
            <option value="">Мои кампании…</option>
            {known.map((c) => (
              <option key={c.id} value={c.keitaro_id}>
                {c.keitaro_id} · {c.name}
              </option>
            ))}
          </select>
        )}
      </div>

      {error && <div className="error">{error}</div>}
      {loading && <div className="muted pad">Загружаю…</div>}

      {campaign && !loading && (
        <>
          <div className="campaign-head">
            <h2>{campaign.name}</h2>
            <span className="muted">
              #{campaign.keitaro_id}
              {campaign.alias && ` · ${campaign.alias}`}
              {' · '}
              <a href={ADMIN_URL + campaign.keitaro_id} target="_blank" rel="noreferrer">
                открыть в Keitaro
              </a>
            </span>
          </div>

          {campaign.streams.map((s) => (
            <StreamCard key={s.id} stream={s} onChange={updateStream} onError={setError} />
          ))}
        </>
      )}
    </div>
  )
}