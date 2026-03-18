import { useState, useEffect } from 'react'

const STORAGE_KEY = 'amazon_lister_credentials'

export default function Settings({ isOpen, onClose, mode, onModeChange }) {
  const [credentials, setCredentials] = useState({
    refresh_token: '',
    client_id: '',
    client_secret: '',
    seller_id: '',
  })
  const [status, setStatus] = useState(null)
  const [connecting, setConnecting] = useState(false)

  useEffect(() => {
    const saved = localStorage.getItem(STORAGE_KEY)
    if (saved) {
      try {
        setCredentials(JSON.parse(saved))
      } catch {}
    }
  }, [])

  const handleChange = (field, value) => {
    setCredentials(prev => ({ ...prev, [field]: value }))
  }

  const handleConnect = async () => {
    setConnecting(true)
    setStatus(null)

    // Save to localStorage
    localStorage.setItem(STORAGE_KEY, JSON.stringify(credentials))

    try {
      const res = await fetch('/api/connect', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(credentials),
      })
      const data = await res.json()

      if (data.error) {
        setStatus({ type: 'error', message: data.error })
      } else {
        setStatus({ type: 'success', message: data.message })
        onModeChange('live')
      }
    } catch (err) {
      setStatus({ type: 'error', message: 'Failed to connect to backend' })
    }
    setConnecting(false)
  }

  const handleDisconnect = async () => {
    try {
      await fetch('/api/disconnect', { method: 'POST' })
      onModeChange('demo')
      setStatus({ type: 'info', message: 'Switched to demo mode' })
    } catch {}
  }

  const handleClear = () => {
    localStorage.removeItem(STORAGE_KEY)
    setCredentials({ refresh_token: '', client_id: '', client_secret: '', seller_id: '' })
    handleDisconnect()
  }

  if (!isOpen) return null

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal" onClick={e => e.stopPropagation()}>
        <div className="modal-header">
          <h2>Amazon SP-API Settings</h2>
          <button className="modal-close" onClick={onClose}>&times;</button>
        </div>

        <div className="modal-body">
          <p className="settings-desc">
            Connect your Amazon Seller account to use live data. Credentials are stored
            locally in your browser — never sent anywhere except your own backend.
          </p>

          <div className="settings-status">
            <span className={`status-dot ${mode === 'live' ? 'live' : 'demo'}`} />
            <span>Currently: <strong>{mode === 'live' ? 'Connected (Live)' : 'Demo Mode'}</strong></span>
          </div>

          <div className="form-group">
            <label>Refresh Token <span className="required">*</span></label>
            <input
              type="password"
              value={credentials.refresh_token}
              onChange={e => handleChange('refresh_token', e.target.value)}
              placeholder="Atzr|..."
            />
          </div>

          <div className="form-group">
            <label>LWA Client ID <span className="required">*</span></label>
            <input
              type="text"
              value={credentials.client_id}
              onChange={e => handleChange('client_id', e.target.value)}
              placeholder="amzn1.application-oa2-client...."
            />
          </div>

          <div className="form-group">
            <label>LWA Client Secret <span className="required">*</span></label>
            <input
              type="password"
              value={credentials.client_secret}
              onChange={e => handleChange('client_secret', e.target.value)}
              placeholder="amzn1.oa2-cs.v1...."
            />
          </div>

          <div className="form-group">
            <label>Seller ID <span className="optional">(optional)</span></label>
            <input
              type="text"
              value={credentials.seller_id}
              onChange={e => handleChange('seller_id', e.target.value)}
              placeholder="A1B2C3D4E5F6G7"
            />
            <span className="form-hint">Required for adding listings. Found in Seller Central under Account Info.</span>
          </div>

          {status && (
            <div className={`settings-alert ${status.type}`}>
              {status.message}
            </div>
          )}

          <div className="settings-actions">
            {mode === 'live' ? (
              <button className="btn secondary" onClick={handleDisconnect}>
                Switch to Demo
              </button>
            ) : (
              <button
                className="btn primary"
                onClick={handleConnect}
                disabled={connecting || !credentials.refresh_token || !credentials.client_id || !credentials.client_secret}
              >
                {connecting ? 'Connecting...' : 'Connect to Amazon'}
              </button>
            )}
            <button className="btn secondary" onClick={handleClear}>
              Clear Credentials
            </button>
          </div>

          <details className="setup-guide">
            <summary>How to get SP-API credentials</summary>
            <ol>
              <li>Log in to <strong>Amazon Seller Central</strong></li>
              <li>Go to <strong>Apps & Services &gt; Develop Apps</strong></li>
              <li>Click <strong>"Add new app client"</strong></li>
              <li>Select <strong>SP API</strong> as the API type</li>
              <li>Fill in the app name (e.g., "Inventory Lister")</li>
              <li>For IAM ARN, you'll need an AWS account — create one and set up an IAM user with the <code>SellingPartnerAPIRole</code></li>
              <li>Under <strong>Roles</strong>, request these:
                <ul>
                  <li>Product Listing</li>
                  <li>Pricing</li>
                  <li>Inventory</li>
                </ul>
              </li>
              <li>Submit and wait for approval (usually 1-3 days)</li>
              <li>Once approved, go to <strong>Authorize</strong> to generate your <strong>Refresh Token</strong></li>
              <li>Your <strong>Client ID</strong> and <strong>Client Secret</strong> are on the app detail page under "LWA Credentials"</li>
              <li>Your <strong>Seller ID</strong> is under <strong>Settings &gt; Account Info &gt; Merchant Token</strong></li>
            </ol>
          </details>
        </div>
      </div>
    </div>
  )
}
