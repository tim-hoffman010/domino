import React, { useState, useRef, useEffect } from 'react'
import { GitFork, Globe2, Waypoints, ChartNoAxesCombined } from 'lucide-react'

const kinds = [
  { label: 'Initiating event', icon: Globe2 },
  { label: 'Intermediate event', icon: Waypoints },
  { label: 'Market outcome', icon: ChartNoAxesCombined },
]

function StageHeadings({ columns }) {
  return (
    <div className="stages">
      <small id="stage-0">Initiating event</small>
      {columns > 2 && (
        <small id="stage-1" style={{ flexGrow: columns - 2 }}>
          Intermediate events
        </small>
      )}
      <small id="stage-2">Market outcomes</small>
    </div>
  )
}

// Positions are in column units (100 wide) so paths and nodes scale together.
function layout(event, paths) {
  const columns = Math.max(2, ...paths.map((p) => p.length))
  const height = Math.max(214, paths.length * 150)
  const root = { event, kind: 0, id: 'root', x: 50, y: height / 2 }
  const nodes = [root]
  const edges = []
  paths.forEach((path, row) => {
    let previous = root
    path.slice(1).forEach((item, i) => {
      const last = i === path.length - 2
      const node = {
        event: item,
        id: row + '-' + i,
        kind: last ? 2 : 1,
        row,
        step: i + 1,
        x: 50 + 100 * (last ? columns - 1 : i + 1),
        y: ((row + 0.5) * height) / paths.length,
      }
      // Complete the fan-out before the second column, including direct chains.
      const start = previous.x + 36
      const end = node.x - 36
      const bend = start + 14
      edges.push({
        row,
        id: node.id,
        d: `M${start} ${previous.y} C${bend} ${previous.y} ${bend} ${node.y} ${start + 28} ${node.y} H${end}`,
      })
      nodes.push(node)
      previous = node
    })
  })
  return { nodes, edges, columns, height }
}

export default function Graph({ event, regime, focus, children }) {
  const paths = regime?.paths || []
  const { nodes, edges, columns, height } = layout(event, paths)
  const [selected, setSelected] = useState(
    focus == null ? 'root' : focus + '-' + (paths[focus].length - 2),
  )
  const viewport = useRef()
  const selectedNode = useRef()
  const current = nodes.find((n) => n.id === selected)
  const { label, icon: Icon } = kinds[current.kind]
  useEffect(() => {
    const el = viewport.current
    if (!el) return
    if (selected === 'root') {
      el.scrollLeft = 0
      el.scrollTop = window.innerWidth <= 780 ? 0 : (el.scrollHeight - el.clientHeight) / 2
    } else {
      selectedNode.current?.scrollIntoView?.({ block: 'nearest', inline: 'nearest' })
    }
  }, [selected])
  return (
    <>
      {regime && (
        <p id="regime-description" aria-live="polite">
          {regime.description}
        </p>
      )}
      {children}
      {!paths.length ? (
        <div className="empty">
          <GitFork />
          <h2>{regime ? 'No plausible chains found' : 'No matching instrument found'}</h2>
          <p>
            {regime
              ? 'Try different conditions or refine the initiating event.'
              : 'No eligible instrument was identified. Try naming a specific instrument.'}
          </p>
        </div>
      ) : (
        <>
          <StageHeadings columns={columns} />
          <div className="viewport" ref={viewport}>
            <div
              className="graph"
              style={{
                width: 'max(100%, ' + columns * 300 + 'px)',
                height,
              }}
            >
              <svg
                aria-hidden="true"
                className="wires"
                viewBox={'0 0 ' + columns * 100 + ' ' + height}
                preserveAspectRatio="none"
              >
                {edges.map((edge) => (
                  <path
                    key={edge.id}
                    className={current.row === edge.row ? 'active' : ''}
                    d={edge.d}
                    vectorEffect="non-scaling-stroke"
                  />
                ))}
              </svg>
              {nodes.map((n) => (
                <React.Fragment key={n.id}>
                  {n.step === 1 && <span className="branch">Chain {n.row + 1}</span>}
                  <button
                    ref={n === current ? selectedNode : null}
                    className={'node type' + n.kind}
                    style={{ left: n.x / columns + '%', top: n.y, width: 72 / columns + '%' }}
                    aria-describedby={'stage-' + n.kind}
                    aria-pressed={n === current}
                    onClick={() => setSelected(n.id)}
                  >
                    <strong>{n.event.name}</strong>
                    {n.kind !== 0 && <i />}
                    {n.kind !== 2 && <i className="out" />}
                  </button>
                </React.Fragment>
              ))}
            </div>
          </div>
          <article aria-live="polite">
            <div className="tile">
              <Icon />
            </div>
            <div className="details">
              <small>
                {label}
                {current.row != null && ' · Chain ' + (current.row + 1)}
              </small>
              <h2>{current.event.name}</h2>
              <p>{current.event.description}</p>
            </div>
          </article>
        </>
      )}
    </>
  )
}
