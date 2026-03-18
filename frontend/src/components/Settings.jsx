import { useState, useEffect } from 'react'

const STORAGE_KEY = 'amazon_lister_credentials'
const KEEPA_KEY = 'amazon_lister_keepa'
const SELLERAMP_KEY = 'amazon_lister_selleramp'

export default function Settings({ isOpen, onClose, mode, onModeChange, apiStatus, onApiStatusChange }) {
  const [credentials, setCredentials] = useState({
    refresh_token: '',
    client_id: '',
    client_secret: '',
    seller_id: '',
  })
  const [keepaKey, setKeepaKey] = useState('')
  const [sellerampKey, setSellerampKey] = useState('')
  const [status, setStatus] = useState(null)
  const [connecting, setConnecting] = useState(null) // 'amazon', 'keepa', 'selleramp', or null
  const [activeTab, setActiveTab] = useState('amazon')

  useEffect(() => {
    const saved = localStorage.getItem(STORAGE_KEY)
    if (saved) try { setCredentials(JSON.parse(saved)) } catch {}
    const savedKeepa = localStorage.getItem(KEEPA_KEY)
    if (savedKeepa) setKeepaKey(savedKeepa)
    const savedSA = localStorage.getItem(SELLERAMP_KEY)
    if (savedSA) setSellerampKey(savedSA)
  }, [])

  const handleChange = (field, value) => {
    setCredentials(prev => ({ ...prev, [field]: value }))
  }

  const handleConnect = async () => {
    setConnecting('amazon')
    setStatus(null)
    localStorage.setItem(STORAGE_KEY, JSON.stringify(credentials))
    try {
      const res = await fetch('/api/connect', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(credentials),
      })
      const data = await res.json()
      if (data.error) setStatus({ type: 'error', message: data.error })
      else { setStatus({ type: 'success', message: data.message }); onModeChange('live') }
    } catch { setStatus({ type: 'error', message: 'Failed to connect to backend' }) }
    setConnecting(null)
  }

  const handleDisconnect = async () => {
    await fetch('/api/disconnect', { method: 'POST' })
    onModeChange('demo')
    setStatus({ type: 'info', message: 'Switched to demo mode' })
  }

  const handleConnectKeepa = async () => {
    setConnecting('keepa')
    setStatus(null)
    localStorage.setItem(KEEPA_KEY, keepaKey)
    try {
      const res = await fetch('/api/connect-keepa', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ api_key: keepaKey }),
      })
      const data = await res.json()
      if (data.error) setStatus({ type: 'error', message: data.error })
      else { setStatus({ type: 'success', message: data.message }); onApiStatusChange(s => ({ ...s, keepa: 'live' })) }
    } catch { setStatus({ type: 'error', message: 'Failed to connect Keepa' }) }
    setConnecting(null)
  }

  const handleDisconnectKeepa = async () => {
    await fetch('/api/disconnect-keepa', { method: 'POST' })
    onApiStatusChange(s => ({ ...s, keepa: 'demo' }))
    setStatus({ type: 'info', message: 'Keepa switched to demo mode' })
  }

  const handleConnectSellerAmp = async () => {
    setConnecting('selleramp')
    setStatus(null)
    localStorage.setItem(SELLERAMP_KEY, sellerampKey)
    try {
      const res = await fetch('/api/connect-selleramp', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ api_key: sellerampKey }),
      })
      const data = await res.json()
      if (data.error) setStatus({ type: 'error', message: data.error })
      else { setStatus({ type: 'success', message: data.message }); onApiStatusChange(s => ({ ...s, selleramp: 'live' })) }
    } catch { setStatus({ type: 'error', message: 'Failed to connect SellerAmp' }) }
    setConnecting(null)
  }

  const handleDisconnectSellerAmp = async () => {
    await fetch('/api/disconnect-selleramp', { method: 'POST' })
    onApiStatusChange(s => ({ ...s, selleramp: 'demo' }))
    setStatus({ type: 'info', message: 'SellerAmp switched to demo mode' })
  }

  const handleClearAll = () => {
    localStorage.removeItem(STORAGE_KEY)
    localStorage.removeItem(KEEPA_KEY)
    localStorage.removeItem(SELLERAMP_KEY)
    setCredentials({ refresh_token: '', client_id: '', client_secret: '', seller_id: '' })
    setKeepaKey('')
    setSellerampKey('')
    handleDisconnect()
    handleDisconnectKeepa()
    handleDisconnectSellerAmp()
  }

  if (!isOpen) return null

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal" onClick={e => e.stopPropagation()}>
        <div className="modal-header">
          <h2>API Settings</h2>
          <button className="modal-close" onClick={onClose}>&times;</button>
        </div>

        <div className="modal-body">
          <p className="settings-desc">
            Connect your APIs for live data. All keys are stored locally in your browser.
          </p>

          <div className="api-status-row">
            <div className="api-status-item">
              <span className={`status-dot ${mode === 'live' ? 'live' : 'demo'}`} />
              <span>SP-API</span>
            </div>
            <div className="api-status-item">
              <span className={`status-dot ${apiStatus.keepa === 'live' ? 'live' : 'demo'}`} />
              <span>Keepa</span>
            </div>
            <div className="api-status-item">
              <span className={`status-dot ${apiStatus.selleramp === 'live' ? 'live' : 'demo'}`} />
              <span>SellerAmp</span>
            </div>
          </div>

          <div className="settings-tabs">
            <button className={activeTab === 'amazon' ? 'active' : ''} onClick={() => { setActiveTab('amazon'); setStatus(null) }}>Amazon SP-API</button>
            <button className={activeTab === 'keepa' ? 'active' : ''} onClick={() => { setActiveTab('keepa'); setStatus(null) }}>Keepa</button>
            <button className={activeTab === 'selleramp' ? 'active' : ''} onClick={() => { setActiveTab('selleramp'); setStatus(null) }}>SellerAmp</button>
          </div>

          {activeTab === 'amazon' && (
            <>
              <div className="form-group">
                <label>Refresh Token <span className="required">*</span></label>
                <input type="password" value={credentials.refresh_token} onChange={e => handleChange('refresh_token', e.target.value)} placeholder="Atzr|..." />
              </div>
              <div className="form-group">
                <label>LWA Client ID <span className="required">*</span></label>
                <input type="text" value={credentials.client_id} onChange={e => handleChange('client_id', e.target.value)} placeholder="amzn1.application-oa2-client...." />
              </div>
              <div className="form-group">
                <label>LWA Client Secret <span className="required">*</span></label>
                <input type="password" value={credentials.client_secret} onChange={e => handleChange('client_secret', e.target.value)} placeholder="amzn1.oa2-cs.v1...." />
              </div>
              <div className="form-group">
                <label>Seller ID <span className="optional">(optional)</span></label>
                <input type="text" value={credentials.seller_id} onChange={e => handleChange('seller_id', e.target.value)} placeholder="A1B2C3D4E5F6G7" />
                <span className="form-hint">Required for adding listings.</span>
              </div>
              <div className="settings-actions">
                {mode === 'live' ? (
                  <button className="btn secondary" onClick={handleDisconnect}>Disconnect</button>
                ) : (
                  <button className="btn primary" onClick={handleConnect}
                    disabled={connecting === 'amazon' || !credentials.refresh_token || !credentials.client_id || !credentials.client_secret}>
                    {connecting === 'amazon' ? 'Connecting...' : 'Connect'}
                  </button>
                )}
              </div>
            </>
          )}

          {activeTab === 'keepa' && (
            <>
              <p className="settings-desc" style={{marginBottom: 12}}>
                Keepa provides historical pricing, sales rank trends, and Buy Box history.
                Needed for the "No Buy Box" fallback pricing rule.
              </p>
              <div className="form-group">
                <label>Keepa API Key <span className="required">*</span></label>
                <input type="password" value={keepaKey} onChange={e => setKeepaKey(e.target.value)} placeholder="Your Keepa API key..." />
                <span className="form-hint">Get your key from keepa.com under Settings &gt; API</span>
              </div>
              <div className="settings-actions">
                {apiStatus.keepa === 'live' ? (
                  <button className="btn secondary" onClick={handleDisconnectKeepa}>Disconnect</button>
                ) : (
                  <button className="btn primary" onClick={handleConnectKeepa} disabled={connecting === 'keepa' || !keepaKey}>
                    {connecting === 'keepa' ? 'Connecting...' : 'Connect Keepa'}
                  </button>
                )}
              </div>
            </>
          )}

          {activeTab === 'selleramp' && (
            <>
              <p className="settings-desc" style={{marginBottom: 12}}>
                SellerAmp SAS provides detailed offer breakdowns — FBA vs FBM sellers,
                Buy Box winner analysis, and restriction/hazmat alerts.
              </p>
              <div className="form-group">
                <label>SellerAmp API Key <span className="required">*</span></label>
                <input type="password" value={sellerampKey} onChange={e => setSellerampKey(e.target.value)} placeholder="Your SellerAmp SAS API key..." />
                <span className="form-hint">Get your key from sas.selleramp.com under Settings &gt; API</span>
              </div>
              <div className="settings-actions">
                {apiStatus.selleramp === 'live' ? (
                  <button className="btn secondary" onClick={handleDisconnectSellerAmp}>Disconnect</button>
                ) : (
                  <button className="btn primary" onClick={handleConnectSellerAmp} disabled={connecting === 'selleramp' || !sellerampKey}>
                    {connecting === 'selleramp' ? 'Connecting...' : 'Connect SellerAmp'}
                  </button>
                )}
              </div>
            </>
          )}

          {status && (
            <div className={`settings-alert ${status.type}`} style={{marginTop: 16}}>
              {status.message}
            </div>
          )}

          <div className="settings-actions" style={{marginTop: 20, borderTop: '1px solid var(--border)', paddingTop: 16}}>
            <button className="btn secondary" onClick={handleClearAll}>Clear All Credentials</button>
          </div>
        </div>
      </div>
    </div>
  )
}
