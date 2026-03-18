import { useState, useMemo } from 'react'

export default function ResultsTable({ results, onAddListings, onDownloadFlatFile, onBack }) {
  const [selected, setSelected] = useState(() => {
    // Pre-select profitable items that aren't already listed
    const ids = new Set()
    results.forEach((r, i) => {
      if (r.status === 'found' && !r.already_listed && r.margin > 0) ids.add(i)
    })
    return ids
  })
  const [sortBy, setSortBy] = useState('margin')
  const [sortDir, setSortDir] = useState('desc')
  const [filter, setFilter] = useState('new') // 'all', 'new', 'profitable'

  const filtered = useMemo(() => {
    let items = results.map((r, i) => ({ ...r, _idx: i }))

    if (filter === 'new') {
      items = items.filter(r => !r.already_listed && r.status === 'found')
    } else if (filter === 'profitable') {
      items = items.filter(r => r.margin > 15 && !r.already_listed && r.status === 'found')
    }

    items.sort((a, b) => {
      const av = a[sortBy] ?? 0
      const bv = b[sortBy] ?? 0
      return sortDir === 'asc' ? av - bv : bv - av
    })

    return items
  }, [results, sortBy, sortDir, filter])

  const handleSort = (col) => {
    if (sortBy === col) setSortDir(d => d === 'asc' ? 'desc' : 'asc')
    else { setSortBy(col); setSortDir('desc') }
  }

  const toggleAll = () => {
    const filteredIdxs = filtered.map(r => r._idx)
    if (filteredIdxs.every(i => selected.has(i))) {
      const next = new Set(selected)
      filteredIdxs.forEach(i => next.delete(i))
      setSelected(next)
    } else {
      const next = new Set(selected)
      filteredIdxs.forEach(i => next.add(i))
      setSelected(next)
    }
  }

  const toggle = (idx) => {
    const next = new Set(selected)
    if (next.has(idx)) next.delete(idx)
    else next.add(idx)
    setSelected(next)
  }

  const getSelectedItems = () => results.filter((_, i) => selected.has(i))

  const stats = useMemo(() => {
    const found = results.filter(r => r.status === 'found')
    const newItems = found.filter(r => !r.already_listed)
    const profitable = newItems.filter(r => r.margin > 0)
    const totalProfit = profitable.reduce((s, r) => s + r.profit, 0)
    return { found: found.length, notFound: results.length - found.length, newItems: newItems.length, profitable: profitable.length, totalProfit }
  }, [results])

  const SortIcon = ({ col }) => {
    if (sortBy !== col) return <span className="sort-icon dim">&uarr;&darr;</span>
    return <span className="sort-icon">{sortDir === 'asc' ? '\u2191' : '\u2193'}</span>
  }

  return (
    <div className="table-section">
      <div className="stats-bar">
        <div className="stat">
          <span className="stat-num">{stats.found}</span>
          <span className="stat-label">ASINs Found</span>
        </div>
        <div className="stat">
          <span className="stat-num">{stats.notFound}</span>
          <span className="stat-label">Not Found</span>
        </div>
        <div className="stat">
          <span className="stat-num">{stats.newItems}</span>
          <span className="stat-label">New (Not Listed)</span>
        </div>
        <div className="stat highlight">
          <span className="stat-num">{stats.profitable}</span>
          <span className="stat-label">Profitable</span>
        </div>
        <div className="stat highlight">
          <span className="stat-num">${stats.totalProfit.toFixed(2)}</span>
          <span className="stat-label">Est. Total Profit</span>
        </div>
      </div>

      <div className="table-header">
        <div className="filter-tabs">
          <button className={filter === 'all' ? 'active' : ''} onClick={() => setFilter('all')}>All ({results.length})</button>
          <button className={filter === 'new' ? 'active' : ''} onClick={() => setFilter('new')}>New Only ({stats.newItems})</button>
          <button className={filter === 'profitable' ? 'active' : ''} onClick={() => setFilter('profitable')}>Profitable ({stats.profitable})</button>
        </div>
        <div className="table-actions">
          <button className="btn secondary" onClick={onBack}>Back</button>
          <button className="btn secondary" onClick={() => onDownloadFlatFile(getSelectedItems())}>
            Download Flat File
          </button>
          <button className="btn primary" onClick={() => onAddListings(getSelectedItems())} disabled={selected.size === 0}>
            Add to Inventory ({selected.size})
          </button>
        </div>
      </div>

      <div className="table-wrapper">
        <table className="results-table">
          <thead>
            <tr>
              <th>
                <input
                  type="checkbox"
                  checked={filtered.length > 0 && filtered.every(r => selected.has(r._idx))}
                  onChange={toggleAll}
                />
              </th>
              <th>Product</th>
              <th>ASIN</th>
              <th className="right clickable" onClick={() => handleSort('cost')}>
                Cost <SortIcon col="cost" />
              </th>
              <th className="right clickable" onClick={() => handleSort('buy_box_price')}>
                Buy Box <SortIcon col="buy_box_price" />
              </th>
              <th className="right clickable" onClick={() => handleSort('total_fees')}>
                Fees <SortIcon col="total_fees" />
              </th>
              <th className="right clickable" onClick={() => handleSort('profit')}>
                Profit <SortIcon col="profit" />
              </th>
              <th className="right clickable" onClick={() => handleSort('margin')}>
                Margin <SortIcon col="margin" />
              </th>
              <th className="right clickable" onClick={() => handleSort('num_sellers')}>
                Sellers <SortIcon col="num_sellers" />
              </th>
              <th className="right clickable" onClick={() => handleSort('sales_rank')}>
                Rank <SortIcon col="sales_rank" />
              </th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {filtered.map((r) => (
              <tr key={r._idx} className={`${selected.has(r._idx) ? 'selected' : ''} ${r.already_listed ? 'already-listed' : ''}`}>
                <td>
                  <input
                    type="checkbox"
                    checked={selected.has(r._idx)}
                    onChange={() => toggle(r._idx)}
                    disabled={r.status !== 'found'}
                  />
                </td>
                <td className="product-cell">
                  <span className="product-name">{r.title || r.name || '—'}</span>
                </td>
                <td className="mono">{r.asin || '—'}</td>
                <td className="right">${(r.cost || 0).toFixed(2)}</td>
                <td className="right">{r.buy_box_price ? `$${r.buy_box_price.toFixed(2)}` : '—'}</td>
                <td className="right">{r.total_fees ? `$${r.total_fees.toFixed(2)}` : '—'}</td>
                <td className={`right ${r.profit > 0 ? 'positive' : r.profit < 0 ? 'negative' : ''}`}>
                  {r.profit !== undefined ? `$${r.profit.toFixed(2)}` : '—'}
                </td>
                <td className={`right ${r.margin > 20 ? 'positive' : r.margin > 0 ? 'neutral' : r.margin < 0 ? 'negative' : ''}`}>
                  {r.margin !== undefined ? `${r.margin.toFixed(1)}%` : '—'}
                </td>
                <td className="right">{r.num_sellers || '—'}</td>
                <td className="right">{r.sales_rank ? `#${r.sales_rank.toLocaleString()}` : '—'}</td>
                <td>
                  {r.status === 'not_found' && <span className="tag not-found">Not Found</span>}
                  {r.already_listed && <span className="tag already">Already Listed</span>}
                  {r.status === 'found' && !r.already_listed && r.margin > 15 && <span className="tag profitable">Profitable</span>}
                  {r.status === 'found' && !r.already_listed && r.margin > 0 && r.margin <= 15 && <span className="tag low-margin">Low Margin</span>}
                  {r.status === 'found' && !r.already_listed && r.margin <= 0 && <span className="tag negative-margin">No Profit</span>}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
