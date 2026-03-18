import { useState, useMemo } from 'react'

const FLAG_LABELS = {
  no_buy_box: 'No Buy Box',
  buy_box_is_fbm: 'BB is FBM',
  using_90d_avg: '90d Avg Price',
  using_90d_fba_avg: '90d FBA Avg',
  no_fba_offers: 'No FBA Offers',
  unknown_fulfillment: 'Unknown Fulfillment',
  insufficient_data: 'Low Data',
  hazmat: 'HAZMAT',
  ip_risk: 'IP Risk',
  restricted: 'Restricted',
}

const STRATEGY_LABELS = {
  match_buy_box: 'Match Buy Box',
  undercut_fba: 'Undercut FBA',
  historical_avg: '90d Average',
  historical_fba_avg: '90d FBA Avg',
  fallback_lowest: 'Lowest Price',
}

export default function ResultsTable({ results, onAddListings, onDownloadFlatFile, onBack }) {
  const [selected, setSelected] = useState(() => {
    const ids = new Set()
    results.forEach((r, i) => {
      if (r.status === 'found' && !r.already_listed && r.margin > 0) ids.add(i)
    })
    return ids
  })
  const [sortBy, setSortBy] = useState('margin')
  const [sortDir, setSortDir] = useState('desc')
  const [filter, setFilter] = useState('new')
  const [expandedRow, setExpandedRow] = useState(null)

  const filtered = useMemo(() => {
    let items = results.map((r, i) => ({ ...r, _idx: i }))

    if (filter === 'new') {
      items = items.filter(r => !r.already_listed && r.status === 'found')
    } else if (filter === 'profitable') {
      items = items.filter(r => r.margin > 15 && !r.already_listed && r.status === 'found')
    } else if (filter === 'flagged') {
      items = items.filter(r => r.pricing_flags && r.pricing_flags.length > 0 && r.status === 'found')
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
    const flagged = found.filter(r => r.pricing_flags && r.pricing_flags.length > 0)
    return { found: found.length, notFound: results.length - found.length, newItems: newItems.length, profitable: profitable.length, totalProfit, flagged: flagged.length }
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
        {stats.flagged > 0 && (
          <div className="stat flagged">
            <span className="stat-num">{stats.flagged}</span>
            <span className="stat-label">Flagged</span>
          </div>
        )}
      </div>

      <div className="table-header">
        <div className="filter-tabs">
          <button className={filter === 'all' ? 'active' : ''} onClick={() => setFilter('all')}>All ({results.length})</button>
          <button className={filter === 'new' ? 'active' : ''} onClick={() => setFilter('new')}>New Only ({stats.newItems})</button>
          <button className={filter === 'profitable' ? 'active' : ''} onClick={() => setFilter('profitable')}>Profitable ({stats.profitable})</button>
          {stats.flagged > 0 && <button className={filter === 'flagged' ? 'active' : ''} onClick={() => setFilter('flagged')}>Flagged ({stats.flagged})</button>}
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
              <th><input type="checkbox" checked={filtered.length > 0 && filtered.every(r => selected.has(r._idx))} onChange={toggleAll} /></th>
              <th>Product</th>
              <th>ASIN</th>
              <th className="right clickable" onClick={() => handleSort('cost')}>Cost <SortIcon col="cost" /></th>
              <th className="right clickable" onClick={() => handleSort('recommended_price')}>Rec. Price <SortIcon col="recommended_price" /></th>
              <th className="right clickable" onClick={() => handleSort('buy_box_price')}>Buy Box <SortIcon col="buy_box_price" /></th>
              <th className="right clickable" onClick={() => handleSort('lowest_fba_price')}>Low FBA <SortIcon col="lowest_fba_price" /></th>
              <th className="right clickable" onClick={() => handleSort('total_fees')}>Fees <SortIcon col="total_fees" /></th>
              <th className="right clickable" onClick={() => handleSort('profit')}>Profit <SortIcon col="profit" /></th>
              <th className="right clickable" onClick={() => handleSort('margin')}>Margin <SortIcon col="margin" /></th>
              <th className="right clickable" onClick={() => handleSort('est_monthly_sales')}>Sales/mo <SortIcon col="est_monthly_sales" /></th>
              <th>Strategy</th>
              <th>Flags</th>
            </tr>
          </thead>
          <tbody>
            {filtered.map((r) => (
              <>
                <tr key={r._idx}
                  className={`${selected.has(r._idx) ? 'selected' : ''} ${r.already_listed ? 'already-listed' : ''} ${r.pricing_flags && r.pricing_flags.some(f => ['hazmat', 'ip_risk', 'restricted'].includes(f)) ? 'alert-row' : ''}`}
                  onClick={() => setExpandedRow(expandedRow === r._idx ? null : r._idx)}
                  style={{cursor: 'pointer'}}
                >
                  <td onClick={e => e.stopPropagation()}>
                    <input type="checkbox" checked={selected.has(r._idx)} onChange={() => toggle(r._idx)} disabled={r.status !== 'found'} />
                  </td>
                  <td className="product-cell">
                    <span className="product-name">{r.title || r.name || '\u2014'}</span>
                  </td>
                  <td className="mono">{r.asin || '\u2014'}</td>
                  <td className="right">${(r.cost || 0).toFixed(2)}</td>
                  <td className="right bold">{r.recommended_price ? `$${r.recommended_price.toFixed(2)}` : '\u2014'}</td>
                  <td className="right">
                    {r.buy_box_price ? `$${r.buy_box_price.toFixed(2)}` : '\u2014'}
                    {r.buy_box_is_fba === false && r.buy_box_price > 0 && <span className="mini-tag fbm">FBM</span>}
                    {r.buy_box_is_fba === true && r.buy_box_price > 0 && <span className="mini-tag fba">FBA</span>}
                  </td>
                  <td className="right">{r.lowest_fba_price ? `$${r.lowest_fba_price.toFixed(2)}` : '\u2014'}</td>
                  <td className="right">{r.total_fees ? `$${r.total_fees.toFixed(2)}` : '\u2014'}</td>
                  <td className={`right ${r.profit > 0 ? 'positive' : r.profit < 0 ? 'negative' : ''}`}>
                    {r.profit !== undefined ? `$${r.profit.toFixed(2)}` : '\u2014'}
                  </td>
                  <td className={`right ${r.margin > 20 ? 'positive' : r.margin > 0 ? 'neutral' : r.margin < 0 ? 'negative' : ''}`}>
                    {r.margin !== undefined ? `${r.margin.toFixed(1)}%` : '\u2014'}
                  </td>
                  <td className="right">{r.est_monthly_sales || '\u2014'}</td>
                  <td>
                    {r.pricing_strategy && <span className={`tag strategy-${r.pricing_strategy}`}>{STRATEGY_LABELS[r.pricing_strategy] || r.pricing_strategy}</span>}
                  </td>
                  <td>
                    {r.status === 'not_found' && <span className="tag not-found">Not Found</span>}
                    {r.already_listed && <span className="tag already">Already Listed</span>}
                    {r.pricing_flags && r.pricing_flags.map(f => (
                      <span key={f} className={`tag flag-${f}`}>{FLAG_LABELS[f] || f}</span>
                    ))}
                  </td>
                </tr>
                {expandedRow === r._idx && r.status === 'found' && (
                  <tr key={`${r._idx}-detail`} className="detail-row">
                    <td colSpan="13">
                      <div className="detail-grid">
                        <div className="detail-section">
                          <h4>Buy Box</h4>
                          <div className="detail-item">
                            <span>Current</span>
                            <span>{r.has_buy_box ? `$${r.buy_box_price.toFixed(2)}` : 'No active Buy Box'}</span>
                          </div>
                          <div className="detail-item">
                            <span>Winner</span>
                            <span>{r.buy_box_seller || '\u2014'} {r.buy_box_is_fba === true ? '(FBA)' : r.buy_box_is_fba === false ? '(FBM)' : ''}</span>
                          </div>
                          <div className="detail-item">
                            <span>90d Average</span>
                            <span>{r.buy_box_avg_90d ? `$${r.buy_box_avg_90d.toFixed(2)}` : '\u2014'}</span>
                          </div>
                        </div>
                        <div className="detail-section">
                          <h4>Offers</h4>
                          <div className="detail-item">
                            <span>Lowest FBA</span>
                            <span>{r.lowest_fba_price ? `$${r.lowest_fba_price.toFixed(2)}` : '\u2014'} {r.lowest_fba_seller ? `(${r.lowest_fba_seller})` : ''}</span>
                          </div>
                          <div className="detail-item">
                            <span>Lowest FBM</span>
                            <span>{r.lowest_fbm_price ? `$${r.lowest_fbm_price.toFixed(2)}` : '\u2014'} {r.lowest_fbm_seller ? `(${r.lowest_fbm_seller})` : ''}</span>
                          </div>
                          <div className="detail-item">
                            <span>FBA / FBM sellers</span>
                            <span>{r.fba_offer_count || 0} FBA / {r.fbm_offer_count || 0} FBM</span>
                          </div>
                          <div className="detail-item">
                            <span>90d Avg FBA</span>
                            <span>{r.lowest_fba_avg_90d ? `$${r.lowest_fba_avg_90d.toFixed(2)}` : '\u2014'}</span>
                          </div>
                        </div>
                        <div className="detail-section">
                          <h4>Sales & Rank</h4>
                          <div className="detail-item">
                            <span>Sales Rank</span>
                            <span>#{(r.sales_rank_current || r.sales_rank || 0).toLocaleString()}</span>
                          </div>
                          <div className="detail-item">
                            <span>90d Avg Rank</span>
                            <span>{r.sales_rank_avg_90d ? `#${r.sales_rank_avg_90d.toLocaleString()}` : '\u2014'}</span>
                          </div>
                          <div className="detail-item">
                            <span>Est. Monthly Sales</span>
                            <span>{r.est_monthly_sales || '\u2014'}</span>
                          </div>
                          <div className="detail-item">
                            <span>Rank Drops (90d)</span>
                            <span>{r.sales_rank_drops_90d || '\u2014'}</span>
                          </div>
                        </div>
                        <div className="detail-section">
                          <h4>Pricing Decision</h4>
                          <div className="detail-item">
                            <span>Strategy</span>
                            <span className="bold">{STRATEGY_LABELS[r.pricing_strategy] || r.pricing_strategy}</span>
                          </div>
                          <div className="detail-item">
                            <span>Recommended Price</span>
                            <span className="bold">${r.recommended_price?.toFixed(2)}</span>
                          </div>
                          <div className="detail-item">
                            <span>FBA Fee (12%)</span>
                            <span>${r.fba_fee?.toFixed(2)}</span>
                          </div>
                          <div className="detail-item">
                            <span>Referral Fee (15%)</span>
                            <span>${r.referral_fee?.toFixed(2)}</span>
                          </div>
                          {r.pricing_flags && r.pricing_flags.length > 0 && (
                            <div className="detail-item">
                              <span>Flags</span>
                              <span>{r.pricing_flags.map(f => FLAG_LABELS[f] || f).join(', ')}</span>
                            </div>
                          )}
                        </div>
                      </div>
                    </td>
                  </tr>
                )}
              </>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
