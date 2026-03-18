import { useRef, useState } from 'react'

export default function FileUpload({ onUpload }) {
  const fileRef = useRef()
  const [dragOver, setDragOver] = useState(false)

  const handleFile = (file) => {
    if (!file) return
    const ext = file.name.split('.').pop().toLowerCase()
    if (!['csv', 'xlsx', 'xls'].includes(ext)) {
      alert('Please upload a CSV or Excel file')
      return
    }
    onUpload(file)
  }

  const handleDrop = (e) => {
    e.preventDefault()
    setDragOver(false)
    handleFile(e.dataTransfer.files[0])
  }

  return (
    <div className="upload-section">
      <div
        className={`drop-zone ${dragOver ? 'drag-over' : ''}`}
        onDragOver={(e) => { e.preventDefault(); setDragOver(true) }}
        onDragLeave={() => setDragOver(false)}
        onDrop={handleDrop}
        onClick={() => fileRef.current.click()}
      >
        <div className="drop-icon">+</div>
        <h2>Upload Distributor Inventory</h2>
        <p>Drag & drop a CSV or Excel file, or click to browse</p>
        <p className="hint">
          The file should have columns for UPC/EAN, product name, and wholesale cost
        </p>
        <input
          ref={fileRef}
          type="file"
          accept=".csv,.xlsx,.xls"
          onChange={(e) => handleFile(e.target.files[0])}
          hidden
        />
      </div>

      <div className="sample-section">
        <p>Don't have a file? <a href="/api/health" onClick={(e) => {
          e.preventDefault()
          // Create a sample CSV and trigger download
          const csv = `SKU,Product Name,UPC,Wholesale Price,Qty Available
LEG-10311,LEGO Icons Orchid Building Set,673419388924,$28.99,12
LEG-75375,LEGO Star Wars Millennium Falcon,673419375818,$52.99,6
LEG-42151,LEGO Technic Bugatti Bolide,673419390095,$29.99,15
LEG-76261,LEGO Marvel Spider-Man Final Battle,673419357142,$179.99,3
LEG-60337,LEGO City Express Passenger Train,673419386654,$114.99,4
LEG-76419,LEGO Harry Potter Hogwarts Castle,673419340533,$99.99,5
LEG-10270,LEGO Creator Expert Modular Bookshop,673419393829,$119.99,2
LEG-21058,LEGO Architecture Great Pyramid of Giza,673419358491,$79.99,7
LEG-76916,LEGO Speed Champions Porsche 963,673419389211,$17.99,20
LEG-10314,LEGO Botanicals Dried Flower Centerpiece,673419375412,$29.99,10
LEG-21333,LEGO Ideas Van Gogh Starry Night,673419393201,$99.99,4
LEG-42621,LEGO Friends Heartlake City Hospital,673419356008,$59.99,8`
          const blob = new Blob([csv], { type: 'text/csv' })
          const url = URL.createObjectURL(blob)
          const a = document.createElement('a')
          a.href = url
          a.download = 'sample_inventory.csv'
          a.click()
          URL.revokeObjectURL(url)
        }}>Download sample CSV</a></p>
      </div>
    </div>
  )
}
