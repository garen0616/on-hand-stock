import { useMemo, useState } from 'react'
import './App.css'
import type { AnalysisResult } from './types'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000'

function App() {
  const [file, setFile] = useState<File | null>(null)
  const [isUploading, setIsUploading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [result, setResult] = useState<AnalysisResult | null>(null)

  const totals = useMemo(() => {
    if (!result) return null
    return {
      invested: result.totals.invested.toFixed(2),
      marketValue: result.totals.market_value.toFixed(2),
      pnl: result.totals.pnl.toFixed(2),
    }
  }, [result])

  const handleUpload = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    setError(null)
    setResult(null)

    if (!file) {
      setError('請先選擇要上傳的截圖')
      return
    }

    const formData = new FormData()
    formData.append('file', file)

    try {
      setIsUploading(true)
      const response = await fetch(`${API_BASE_URL}/api/uploads`, {
        method: 'POST',
        body: formData,
      })

      if (!response.ok) {
        throw new Error(`上傳失敗 (${response.status})`)
      }

      const data = (await response.json()) as AnalysisResult
      setResult(data)
    } catch (err) {
      setError(err instanceof Error ? err.message : '上傳時發生未知錯誤')
    } finally {
      setIsUploading(false)
    }
  }

  return (
    <main className="app">
      <section className="upload-card">
        <h1>On-Hand Stock Analyzer</h1>
        <p className="subtitle">
          上傳手機券商或債券庫存截圖，系統會自動計算持倉比例與建議。
        </p>

        <form className="upload-form" onSubmit={handleUpload}>
          <label className="upload-dropzone">
            <input
              type="file"
              accept="image/png,image/jpeg"
              onChange={(event) => setFile(event.target.files?.[0] ?? null)}
            />
            {file ? (
              <span>{file.name}</span>
            ) : (
              <span>拖拉或點擊上傳 PNG / JPG 截圖</span>
            )}
          </label>
          <button type="submit" disabled={isUploading}>
            {isUploading ? '分析中…' : '開始分析'}
          </button>
        </form>
        {error && <p className="error">{error}</p>}
      </section>

      {result && (
        <section className="result-card">
          <header>
            <h2>分析結果</h2>
            <p>生成時間：{new Date(result.generated_at).toLocaleString()}</p>
          </header>

          {totals && (
            <div className="totals">
              <div>
                <small>總投入</small>
                <strong>{totals.invested}</strong>
              </div>
              <div>
                <small>目前市值</small>
                <strong>{totals.marketValue}</strong>
              </div>
              <div>
                <small>損益</small>
                <strong className={result.totals.pnl >= 0 ? 'gain' : 'loss'}>
                  {totals.pnl}
                </strong>
              </div>
            </div>
          )}

          <div className="table-wrapper">
            <table>
              <thead>
                <tr>
                  <th>標的</th>
                  <th>部位</th>
                  <th>成本</th>
                  <th>估算市值</th>
                  <th>損益</th>
                  <th>佔比</th>
                </tr>
              </thead>
              <tbody>
                {result.holdings.map((holding) => (
                  <tr key={holding.symbol}>
                    <td>
                      <strong>{holding.symbol}</strong>
                      <small>{holding.name}</small>
                    </td>
                    <td>{holding.quantity}</td>
                    <td>{holding.cost_basis.toFixed(2)}</td>
                    <td>{holding.market_value?.toFixed(2) ?? '—'}</td>
                    <td className={(holding.pnl ?? 0) >= 0 ? 'gain' : 'loss'}>
                      {holding.pnl?.toFixed(2) ?? '—'}
                    </td>
                    <td>
                      {
                        result.allocation.find(
                          (item) => item.symbol === holding.symbol,
                        )?.allocation_pct
                      }
                      %
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <div className="recommendations">
            <h3>建議</h3>
            <p>{result.recommendations}</p>
          </div>

          {!!result.warnings.length && (
            <div className="warnings">
              <h4>警示</h4>
              <ul>
                {result.warnings.map((warning) => (
                  <li key={warning}>{warning}</li>
                ))}
              </ul>
            </div>
          )}
        </section>
      )}
    </main>
  )
}

export default App
