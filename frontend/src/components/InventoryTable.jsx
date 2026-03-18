import { useState } from 'react'

export default function InventoryTable({ items, fileName, onProceed, onBack }) {
  const [selected, setSelected] = useState(new Set(items.map((_, i) => i)))

  const toggleAll = () => {
    if (selected.size === items.length) {
      setSelected(new Set())
    } else {
      setSelected(new Set(items.map((_, i) => i)))
    }
  }

  const toggle = (i) => {
    const next = new Set(selected)
    if (next.has(i)) next.delete(i)
    else next.add(i)
    setSelected(next)
  }

  const handleProceed = () => {
    const selectedItems = items.filter((_, i) => selected.has(i))
    if (selectedItems.length === 0) {
      alert('Select at least one item')
      return
    }
    onProceed(selectedItems)
  }

  return (
    <div className="table-section">
      <div className="table-header">
        <div>
          <h2>Parsed Inventory</h2>
          <p className="file-info">{fileName} — {items.length} items found, {selected.size} selected</p>
        </div>
        <div className="table-actions">
          <button className="btn secondary" onClick={onBack}>Back</button>
          <button className="btn primary" onClick={handleProceed}>
            Look Up ASINs ({selected.size})
          </button>
        </div>
      </div>

      <div className="table-wrapper">
        <table>
          <thead>
            <tr>
              <th>
                <input
                  type="checkbox"
                  checked={selected.size === items.length}
                  onChange={toggleAll}
                />
              </th>
              <th>SKU</th>
              <th>Product Name</th>
              <th>UPC</th>
              <th className="right">Wholesale Cost</th>
              <th className="right">Qty</th>
            </tr>
          </thead>
          <tbody>
            {items.map((item, i) => (
              <tr key={i} className={selected.has(i) ? 'selected' : ''}>
                <td>
                  <input
                    type="checkbox"
                    checked={selected.has(i)}
                    onChange={() => toggle(i)}
                  />
                </td>
                <td className="mono">{item.sku || '—'}</td>
                <td>{item.name || '—'}</td>
                <td className="mono">{item.upc}</td>
                <td className="right">${item.cost.toFixed(2)}</td>
                <td className="right">{item.qty || '—'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
