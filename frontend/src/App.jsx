import { useState, useEffect } from 'react'
import './App.css'
import FileUpload from './components/FileUpload'
import InventoryTable from './components/InventoryTable'
import ResultsTable from './components/ResultsTable'
import Summary from './components/Summary'
import Settings from './components/Settings'

function App() {
  const [step, setStep] = useState(1)
  const [mode, setMode] = useState('loading')
  const [uploadedItems, setUploadedItems] = useState([])
  const [fileName, setFileName] = useState('')
  const [results, setResults] = useState([])
  const [existingAsins, setExistingAsins] = useState([])
  const [loading, setLoading] = useState(false)
  const [addResults, setAddResults] = useState(null)
  const [settingsOpen, setSettingsOpen] = useState(false)
  const [apiStatus, setApiStatus] = useState({ keepa: 'demo', selleramp: 'demo' })

  useEffect(() => {
    fetch('/api/health')
      .then(r => r.json())
      .then(data => {
        setMode(data.mode)
        setApiStatus({ keepa: data.keepa || 'demo', selleramp: data.selleramp || 'demo' })
      })
      .catch(() => setMode('offline'))
  }, [])

  const handleUpload = async (file) => {
    setLoading(true)
    const formData = new FormData()
    formData.append('file', file)

    try {
      const res = await fetch('/api/upload', { method: 'POST', body: formData })
      const data = await res.json()
      if (data.error) throw new Error(data.error)
      setUploadedItems(data.items)
      setFileName(data.filename)
      setStep(2)
    } catch (err) {
      alert('Upload failed: ' + err.message)
    }
    setLoading(false)
  }

  const handleLookup = async (items) => {
    setLoading(true)
    try {
      const [lookupRes, invRes] = await Promise.all([
        fetch('/api/lookup', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ items }),
        }),
        fetch('/api/existing-inventory'),
      ])

      const lookupData = await lookupRes.json()
      const invData = await invRes.json()

      if (lookupData.error) throw new Error(lookupData.error)

      setExistingAsins(invData.asins || [])

      const enriched = lookupData.results.map(r => ({
        ...r,
        already_listed: invData.asins.includes(r.asin),
      }))

      setResults(enriched)
      setStep(3)
    } catch (err) {
      alert('Lookup failed: ' + err.message)
    }
    setLoading(false)
  }

  const handleAddListings = async (selectedItems) => {
    setLoading(true)
    try {
      const res = await fetch('/api/add-listings', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ items: selectedItems }),
      })
      const data = await res.json()
      setAddResults(data)
      setStep(4)
    } catch (err) {
      alert('Failed to add listings: ' + err.message)
    }
    setLoading(false)
  }

  const handleDownloadFlatFile = async (selectedItems) => {
    try {
      const res = await fetch('/api/generate-flat-file', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ items: selectedItems }),
      })
      const data = await res.json()

      const blob = new Blob([data.csv], { type: 'text/tab-separated-values' })
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = 'amazon_inventory_upload.tsv'
      a.click()
      URL.revokeObjectURL(url)
    } catch (err) {
      alert('Failed to generate flat file: ' + err.message)
    }
  }

  const reset = () => {
    setStep(1)
    setUploadedItems([])
    setResults([])
    setAddResults(null)
    setFileName('')
  }

  return (
    <div className="app">
      <header>
        <div className="header-row">
          <div />
          <div className="header-center">
            <h1>Amazon Inventory Lister</h1>
            <p className="subtitle">
              Upload distributor inventory &rarr; Match ASINs &rarr; Calculate margins &rarr; Add to your store
            </p>
          </div>
          <button className="settings-btn" onClick={() => setSettingsOpen(true)} title="Settings">
            &#9881;
          </button>
        </div>
        <div className="badge-row">
          {mode === 'demo' && <span className="badge demo" onClick={() => setSettingsOpen(true)} style={{cursor:'pointer'}}>DEMO MODE — Click to connect API</span>}
          {mode === 'live' && <span className="badge live">LIVE</span>}
          {mode === 'offline' && <span className="badge offline">API OFFLINE</span>}
        </div>
      </header>

      <Settings
        isOpen={settingsOpen}
        onClose={() => setSettingsOpen(false)}
        mode={mode}
        onModeChange={setMode}
        apiStatus={apiStatus}
        onApiStatusChange={setApiStatus}
      />

      <div className="steps">
        <div className={`step-indicator ${step >= 1 ? 'active' : ''} ${step > 1 ? 'done' : ''}`}>
          <span className="step-num">1</span>
          <span className="step-label">Upload</span>
        </div>
        <div className="step-line" />
        <div className={`step-indicator ${step >= 2 ? 'active' : ''} ${step > 2 ? 'done' : ''}`}>
          <span className="step-num">2</span>
          <span className="step-label">Review</span>
        </div>
        <div className="step-line" />
        <div className={`step-indicator ${step >= 3 ? 'active' : ''} ${step > 3 ? 'done' : ''}`}>
          <span className="step-num">3</span>
          <span className="step-label">Results</span>
        </div>
        <div className="step-line" />
        <div className={`step-indicator ${step >= 4 ? 'active' : ''}`}>
          <span className="step-num">4</span>
          <span className="step-label">Done</span>
        </div>
      </div>

      <main>
        {loading && (
          <div className="loading-overlay">
            <div className="spinner" />
            <p>Processing...</p>
          </div>
        )}

        {step === 1 && <FileUpload onUpload={handleUpload} />}

        {step === 2 && (
          <InventoryTable
            items={uploadedItems}
            fileName={fileName}
            onProceed={handleLookup}
            onBack={() => setStep(1)}
          />
        )}

        {step === 3 && (
          <ResultsTable
            results={results}
            existingAsins={existingAsins}
            onAddListings={handleAddListings}
            onDownloadFlatFile={handleDownloadFlatFile}
            onBack={() => setStep(2)}
          />
        )}

        {step === 4 && (
          <Summary
            results={addResults}
            onStartOver={reset}
          />
        )}
      </main>
    </div>
  )
}

export default App
