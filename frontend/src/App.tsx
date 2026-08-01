import { ChangeEvent, useRef } from 'react'
import { FolderOpen, GitBranch, LoaderCircle, Upload, Waypoints } from 'lucide-react'
import { DependencyGraph, type GraphHandle } from './components/DependencyGraph'
import { DetailsPanel } from './components/DetailsPanel'
import { ProjectTree } from './components/ProjectTree'
import { Toolbar } from './components/Toolbar'
import { useAppStore } from './store'

function App() {
  const inputRef = useRef<HTMLInputElement>(null)
  const graphRef = useRef<GraphHandle>(null)
  const { analysis, loading, error, setLoading, setError, setAnalysis } = useAppStore()

  const analyzeFiles = async (event: ChangeEvent<HTMLInputElement>) => {
    const allFiles = Array.from(event.target.files ?? [])
    const files = allFiles.filter((file) => file.name.endsWith('.py'))
    if (!files.length) {
      setError('선택한 폴더에서 Python 파일을 찾지 못했습니다.')
      return
    }
    setLoading(true)
    setError(null)
    const form = new FormData()
    const paths = files.map((file) => {
      form.append('files', file)
      return file.webkitRelativePath || file.name
    })
    form.append('paths', JSON.stringify(paths))
    try {
      const response = await fetch('/api/analyze', { method: 'POST', body: form })
      const body = await response.json()
      if (!response.ok) throw new Error(body.detail ?? '분석에 실패했습니다.')
      setAnalysis(body)
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : '서버에 연결할 수 없습니다.')
    } finally {
      setLoading(false)
      event.target.value = ''
    }
  }

  return (
    <main className="app-shell">
      <header className="topbar">
        <div className="brand-mark"><Waypoints size={24} /></div>
        <div className="brand-copy">
          <strong>Code Dependency Map</strong>
          <span>Python 프로젝트 의존성 분석</span>
        </div>
        <button className="primary-button" onClick={() => inputRef.current?.click()} disabled={loading}>
          {loading ? <LoaderCircle className="spin" size={17} /> : <FolderOpen size={17} />}
          {loading ? '분석 중…' : '프로젝트 선택'}
        </button>
        <input
          ref={inputRef}
          className="visually-hidden"
          type="file"
          multiple
          onChange={analyzeFiles}
          {...({ webkitdirectory: '', directory: '' } as object)}
        />
        <div className="topbar-spacer" />
        {analysis && (
          <div className="project-state">
            <span className="status-dot" />
            {analysis.summary.project_name}
          </div>
        )}
      </header>

      {analysis ? (
        <div className="workspace">
          <ProjectTree />
          <section className="canvas-panel">
            <Toolbar onFit={() => graphRef.current?.fit()} />
            {analysis.summary.cycles > 0 && (
              <div className="cycle-banner">
                <GitBranch size={17} />
                순환 참조 {analysis.summary.cycles}개 감지됨
                <span>{analysis.cycles[0].join(' → ')}</span>
              </div>
            )}
            <DependencyGraph ref={graphRef} />
          </section>
          <DetailsPanel />
        </div>
      ) : (
        <section className="empty-state">
          <div className="empty-icon"><Upload size={30} /></div>
          <h1>프로젝트 구조를 한눈에</h1>
          <p>Python 프로젝트 폴더를 선택하면 import 관계와 변경 영향 범위를 분석합니다.</p>
          <button className="primary-button large" onClick={() => inputRef.current?.click()} disabled={loading}>
            <FolderOpen size={18} />
            프로젝트 폴더 선택
          </button>
          <div className="empty-notes">
            <span>소스는 저장되지 않습니다</span>
            <span>최대 5,000개 파일</span>
            <span>AST 기반 정적 분석</span>
          </div>
          {error && <div className="error-message">{error}</div>}
        </section>
      )}
      {error && analysis && <div className="toast">{error}</div>}
    </main>
  )
}

export default App

