import { LocateFixed, Search } from 'lucide-react'
import { useAppStore } from '../store'

export function Toolbar({ onFit }: { onFit: () => void }) {
  const { query, setQuery, cycleHighlight, toggleCycles, viewMode, setViewMode } = useAppStore()
  return (
    <div className="toolbar">
      <label className="search-control">
        <Search size={16} />
        <input
          value={query}
          onChange={(event) => setQuery(event.target.value)}
          placeholder={viewMode === 'file' ? '파일 또는 모듈 검색…' : '함수 검색…'}
        />
      </label>
      <button className="tool-button" onClick={onFit}><LocateFixed size={16} /> 맞춤</button>
      
      <div className="segmented-control">
        <button
          className={viewMode === 'file' ? 'active' : ''}
          onClick={() => setViewMode('file')}
        >
          파일 의존성
        </button>
        <button
          className={viewMode === 'function' ? 'active' : ''}
          onClick={() => setViewMode('function')}
        >
          함수 관계도
        </button>
      </div>

      <div className="toolbar-spacer" />
      {viewMode === 'file' && (
        <label className="toggle-control">
          순환 참조 강조
          <input type="checkbox" checked={cycleHighlight} onChange={toggleCycles} />
          <span />
        </label>
      )}
    </div>
  )
}

