import { ArrowDownToLine, ArrowUpFromLine, FileCode2, Files } from 'lucide-react'
import { useAppStore } from '../store'

export function DetailsPanel() {
  const { analysis, selectedId, select } = useAppStore()
  const isFunction = selectedId?.includes('::')

  if (isFunction) {
    const fn = analysis?.functions.find((item) => item.id === selectedId)
    if (!fn) return <aside className="details-panel empty-details">함수를 선택하세요.</aside>

    const dependencies = analysis?.function_edges?.filter(
      (edge) => edge.source === fn.id
    ).map(edge => edge.target) || []

    const dependents = analysis?.function_edges?.filter(
      (edge) => edge.target === fn.id
    ).map(edge => edge.source) || []

    const renderFunctions = (ids: string[], empty: string) => ids.length ? (
      <div className="relation-list">
        {ids.map((id) => {
          const targetFn = analysis?.functions.find((f) => f.id === id)
          const name = targetFn ? targetFn.name : id
          return (
            <button key={id} onClick={() => select(id)}>
              <FileCode2 size={15} />
              <span>{name} <small style={{ color: 'var(--muted)', fontSize: '9px', fontFamily: 'sans-serif' }}>({id.split('::')[0]})</small></span>
              <b>›</b>
            </button>
          )
        })}
      </div>
    ) : <p className="muted">{empty}</p>

    return (
      <aside className="details-panel">
        <div className="panel-title">함수 상세 정보</div>
        <div className="file-heading">
          <div className="file-icon function-icon"><FileCode2 size={23} /></div>
          <div><h2>{fn.name}</h2><p>{fn.file} (Line {fn.lineno}{fn.end_lineno ? `-${fn.end_lineno}` : ''})</p></div>
        </div>
        <div className="metric-grid">
          <div><span>시작 라인</span><strong>{fn.lineno}</strong></div>
          <div><span>끝 라인</span><strong>{fn.end_lineno || '-'}</strong></div>
          <div>
            <span>길이</span>
            <strong>{fn.length}줄</strong>
          </div>
          <div><span>클래스</span><strong>{fn.class_name || '글로벌'}</strong></div>
          <div><span>호출하는 함수</span><strong>{dependencies.length}</strong></div>
          <div><span>호출받는 함수</span><strong>{dependents.length}</strong></div>
        </div>
        <section className="detail-section">
          <h3><ArrowDownToLine size={16} /> 이 함수가 호출하는 함수 ({dependencies.length})</h3>
          {renderFunctions(dependencies, '호출하는 함수가 없습니다.')}
        </section>
        <section className="detail-section">
          <h3><ArrowUpFromLine size={16} /> 이 함수를 호출하는 함수 ({dependents.length})</h3>
          {renderFunctions(dependents, '이 함수를 호출하는 함수가 없습니다.')}
        </section>
      </aside>
    )
  }

  const node = analysis?.nodes.find((item) => item.id === selectedId)
  if (!node) return <aside className="details-panel empty-details">파일을 선택하세요.</aside>

  const renderFiles = (ids: string[], empty: string) => ids.length ? (
    <div className="relation-list">
      {ids.map((id) => (
        <button key={id} onClick={() => select(id)}>
          <FileCode2 size={15} /><span>{id}</span><b>›</b>
        </button>
      ))}
    </div>
  ) : <p className="muted">{empty}</p>

  return (
    <aside className="details-panel">
      <div className="panel-title">파일 상세 정보</div>
      <div className="file-heading">
        <div className="file-icon"><FileCode2 size={23} /></div>
        <div><h2>{node.name}</h2><p>{node.path}</p></div>
      </div>
      <div className="metric-grid">
        <div><span>총 라인</span><strong>{node.metrics.lines}</strong></div>
        <div><span>함수</span><strong>{node.metrics.functions}</strong></div>
        <div><span>클래스</span><strong>{node.metrics.classes}</strong></div>
        <div><span>임포트</span><strong>{node.metrics.imports}</strong></div>
        <div><span>의존성</span><strong>{node.dependencies.length}</strong></div>
        <div><span>피의존 파일</span><strong>{node.dependents.length}</strong></div>
      </div>
      <div className="impact-box">
        <Files size={18} />
        <div><span>변경 영향도</span><strong>{node.impact.length}개 파일</strong></div>
      </div>
      <section className="detail-section">
        <h3><ArrowDownToLine size={16} /> 이 파일이 의존하는 파일 ({node.dependencies.length})</h3>
        {renderFiles(node.dependencies, '프로젝트 내부 의존성이 없습니다.')}
      </section>
      <section className="detail-section">
        <h3><ArrowUpFromLine size={16} /> 이 파일을 의존하는 파일 ({node.dependents.length})</h3>
        {renderFiles(node.dependents, '이 파일을 직접 사용하는 파일이 없습니다.')}
      </section>
      <section className="detail-section">
        <h3><Files size={16} /> 변경 시 영향받는 파일 ({node.impact.length})</h3>
        {renderFiles(node.impact, '변경 영향이 다른 파일로 전파되지 않습니다.')}
      </section>
      <section className="detail-section">
        <h3>
          수정 추천
        </h3>

        {analysis?.suggestions
          .filter((issue) => issue.target === node.id)
          .map((issue) => (
            <div key={issue.target + issue.title}>
              <strong>{issue.title}</strong>
              <p>{issue.description}</p>
              <small>Priority: {issue.priority}</small>
            </div>
          ))
        }

      </section>
    </aside>
  )
}

