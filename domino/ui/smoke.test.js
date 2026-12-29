import { JSDOM } from 'jsdom'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { setTimeout as delay } from 'node:timers/promises'
import example from './fixture.js'

const html = readFileSync('dist/index.html', 'utf8')
const { window } = new JSDOM(html, { url: 'http://localhost:8765' })
globalThis.window = window
globalThis.document = window.document
globalThis.MutationObserver = window.MutationObserver
window.HTMLDialogElement.prototype.showModal = function () {
  this.open = true
}
const find = (s) => document.querySelector(s)
const click = async (s) => {
  find(s).click()
  await delay(10)
}
const examples = [
  'A trade deal passes, oil prices rise.',
  'The Fed holds rates steady.',
  'AMD beats estimates, shares rally.',
]
let exampleRequests = 0
globalThis.fetch = async (url, options) => {
  assert.equal(url, '/api/examples')
  assert.equal(options.method, 'POST')
  exampleRequests++
  return Response.json(examples)
}
await import('./dist' + find('script').getAttribute('src'))
await delay(100)
assert.equal(find('h1').textContent, 'What could move markets?')
assert.equal(find('textarea').value, '')
assert.equal(find('form .primary').disabled, true)
assert.equal(find('.node'), null)
assert.equal(exampleRequests, 1)
assert.deepEqual(
  Array.from(document.querySelectorAll('#examples li'), (el) => el.textContent),
  examples.map((line) => `“${line}”`),
)
assert.equal(find('#examples').style.visibility, 'visible')
assert.doesNotMatch(document.body.textContent, /Scenario explorer|Example|Hormuz/i)
const selectProfile = async (level) => {
  const select = find('.profile select')
  select.value = level
  select.dispatchEvent(new window.Event('change', { bubbles: true }))
  await delay(10)
}
assert.equal(find('.profile select').value, 'Intermediate')
assert.deepEqual(
  Array.from(find('.profile select').options, (o) => o.value),
  ['Beginner', 'Intermediate', 'Advanced', 'Custom'],
)
assert.equal(find('.custom-profile'), null)
async function fill(field, text) {
  Object.getOwnPropertyDescriptor(window.HTMLTextAreaElement.prototype, 'value').set.call(
    field,
    text,
  )
  field.dispatchEvent(new window.Event('input', { bubbles: true }))
  await delay(10)
}
async function submit(text, result, investor_profile = 'Intermediate investor') {
  await fill(find('#hypothesis'), text)
  assert.equal(find('#examples').style.visibility, 'hidden')
  globalThis.fetch = async (url, options) => {
    assert.equal(url, '/api/analyze')
    assert.deepEqual(JSON.parse(options.body), { text, investor_profile })
    return Response.json(result)
  }
  await click('form .primary')
}
await submit(example.event.name, example)
assert.equal(find('.history'), null)
assert.doesNotMatch(document.body.textContent, /Scenario explorer|Example/i)
assert.equal(document.querySelectorAll('.node').length, 5)
assert.deepEqual(
  Array.from(document.querySelectorAll('.stages small'), (el) => el.textContent),
  ['Initiating event', 'Intermediate events', 'Market outcomes'],
)
assert.equal(find('.node small'), null)
function checkRegime(index) {
  const { name, description, paths } = example.regimes[index]
  assert.equal(find('nav [aria-pressed="true"] strong').textContent, name)
  assert.equal(find('#regime-map').getAttribute('aria-label'), name)
  assert.equal(find('#regime-description').textContent, description)
  assert.match(find('nav small').textContent.trim(), /^Regime/)
  assert.doesNotMatch(
    find('.board').textContent,
    /World [0-9]|Shared by all chains|Regime conditions/i,
  )
  assert.equal(find('.type0 strong').textContent, example.event.name)
  assert.deepEqual(
    Array.from(document.querySelectorAll('.type2 strong'), (el) => el.textContent),
    paths.map((path) => path.at(-1).name),
  )
}
checkRegime(0)
await click('nav button:nth-of-type(2)')
checkRegime(1)
await click('.type2')
assert.match(find('article').textContent, /Oil prices hold firm/)
await click('.compare')
assert.equal(document.querySelectorAll('.comparison section').length, 3)
const outcomes = example.regimes.flatMap((regime) => regime.paths.map((path) => path.at(-1)))
assert.deepEqual(
  Array.from(document.querySelectorAll('.comparison button strong'), (el) => el.textContent),
  outcomes.map((outcome) => outcome.name),
)
for (const outcome of outcomes) {
  assert.ok(!find('.comparison').textContent.includes(outcome.description))
}
assert.match(find('.comparison section:nth-child(2) .via').textContent, /Convoys constrain flow/)
await click('.compare')
await click('nav button:nth-of-type(3)')
checkRegime(2)
await click('.compare')
await click('.comparison section:nth-child(2) button:last-child')
checkRegime(1)
assert.match(find('article').textContent, /Freight rates stay elevated/)
assert.equal(find('article p').textContent, example.regimes[1].paths[1].at(-1).description)
assert.equal(find('article button'), null)
await click('.type0')
assert.equal(find('article h2').textContent, example.event.name)
await click('.type2 ~ .type1')
assert.match(find('article').textContent, /Voyage costs stay high/)
await click('.actions .primary')
assert.equal(document.querySelectorAll('dialog textarea').length, 1)
assert.equal(find('dialog #examples li').textContent, `“${examples[0]}”`)
assert.doesNotMatch(find('dialog').textContent, /auto|discovery|validation/i)
assert.equal(find('textarea').value, '')
await selectProfile('Custom')
await fill(find('#hypothesis'), 'Test')
assert.equal(find('form .primary').disabled, true)
await fill(find('.custom-profile'), '  Stocks only  ')
await submit(
  'Test',
  {
    event: { ...example.event, name: 'Verified' },
    hypothesis: { description: 'Original hypothesis' },
    regimes: [{ name: 'Test regime', description: 'Test', rejected: true, paths: [] }],
  },
  'Stocks only',
)
assert.equal(find('h1').textContent, 'Verified')
assert.equal(find('nav'), null)
assert.match(find('.regime-heading').textContent, /Test regime/)
assert.match(find('.chain-count').textContent, /0 chains/)
assert.equal(find('#regime-description').textContent, 'Test')
assert.match(find('.notice').textContent, /unlikely/)
assert.match(find('.empty').textContent, /No plausible chains/)
const history = find('.history select')
assert.equal(history.selectedOptions[0].textContent, 'Analysis 2 — Verified')
assert.doesNotMatch(history.textContent, /auto|discovery|validation|undefined|Example/i)
history.value = '0'
history.dispatchEvent(new window.Event('change', { bubbles: true }))
await delay(10)
assert.equal(find('h1').textContent, example.event.name)
await click('.actions .primary')
assert.equal(find('.profile select').value, 'Custom')
await selectProfile('Beginner')
assert.equal(find('.custom-profile'), null)
await submit(
  'Direct outcome',
  {
    event: example.event,
    regimes: [
      { ...example.regimes[0], paths: [[example.event, example.regimes[0].paths[0].at(-1)]] },
    ],
  },
  'Beginner investor',
)
assert.equal(document.querySelectorAll('.stages small').length, 2)
assert.equal(find('#stage-1'), null)
window.close()
