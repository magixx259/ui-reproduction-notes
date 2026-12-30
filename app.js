'use strict'
const get = id => document.getElementById(id)
const steps = get('steps')
const rows = new Map()
let checked = 0
let finished = false
function add(node, tag, text, className = '') {
  const el = document.createElement(tag)
  el.textContent = text
  el.className = className
  node.append(el)
  return el
}
function log(name, description) {
  const item = add(steps, 'li', '')
  add(item, 'strong', name)
  add(item, 'span', description)
}
function detail(msg, color) {
  get('detail').className = 'detail ' + color
  get('detail').textContent = msg
}
function handle(e) {
  switch (e.event) {
    case 'start':
      log('initialize', 'Connecting over standard input and output')
      break
    case 'ready':
      get('connection').textContent = 'KYROX ' + e.version
      get('connection').className = 'status match'
      steps.lastElementChild.lastElementChild.textContent = 'KYROX ' + e.version + ' connected'
      break
    case 'tools':
      log('tools/list', e.total + ' available · ' + e.selected.length + ' selected for this check')
      break
    case 'invoke':
      log(e.method, e.query ? 'Looking up ' + e.query : 'Reading local records')
      break
    case 'rows':
      steps.lastElementChild.lastElementChild.textContent = e.items.length + ' summaries returned'
      get('items').replaceChildren()
      for (const v of e.items) {
        const group = add(get('items'), 'div', '', 'row')
        const name = add(group, 'div', '')
        add(name, 'strong', v.ticker)
        add(name, 'small', v.name)
        add(group, 'span', String(v.reference_value))
        rows.set(v.ticker, add(group, 'span', 'Pending'))
      }
      get('count').textContent = '0 / ' + rows.size + ' checked'
      break
    case 'result': {
      const bad = e.different.length > 0
      const badge = rows.get(e.ticker)
      badge.className = bad ? 'diff' : 'match'
      badge.textContent = bad ? e.different.join(', ') : '✓ Match'
      const label = e.ticker.toLowerCase() + ' → ' + e.ticker
      steps.lastElementChild.lastElementChild.textContent = label + (bad ? ' · Check detail' : ' · All fields agree')
      checked++
      get('count').textContent = checked + ' / ' + rows.size + ' checked'
      get('meter').style.width = 100 * checked / rows.size + '%'
      break
    }
    case 'end': {
      if (e.total !== rows.size || checked !== e.total) throw Error()
      finished = true
      const n = e.different
      detail(n ? 'Records with differences: ' + n : '✓ All ' + e.total * 3 + ' fields agree across ' + e.total + ' records.', n ? 'diff' : 'match')
      get('go').textContent = 'Check complete'
      break
    }
    case 'error':
      finished = true
      detail(e.message, 'diff')
      get('go').textContent = 'Stopped'
      break
  }
}
get('go').addEventListener('click', async () => {
  get('go').disabled = true
  get('go').textContent = 'Running check…'
  steps.replaceChildren()
  try {
    const response = await fetch('/run', {method: 'POST', headers: {'X-Check': 'catalogue'}})
    if (!response.ok) throw Error()
    const reader = response.body.pipeThrough(new TextDecoderStream()).getReader()
    let buffer = ''
    while (true) {
      const packet = await reader.read()
      if (packet.done) break
      buffer += packet.value
      const events = buffer.split('\n')
      buffer = events.pop()
      for (const event of events) handle(JSON.parse(event))
    }
    if (!finished) throw Error()
  } catch {
    detail('The check did not finish. Restart the local demo to try again.', 'diff')
    get('go').textContent = 'Stopped'
  }
})
