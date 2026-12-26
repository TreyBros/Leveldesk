'use strict'
const $ = (s) => document.querySelector(s)
let data, timer
const el = (tag, text, cls = '') => {
  const x = document.createElement(tag)
  x.textContent = text
  x.className = cls
  return x
}
async function api(path, body) {
  const response = await fetch(
    'api/' + path,
    body
      ? {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', 'X-Desk': data.token },
          body: JSON.stringify(body),
        }
      : {},
  )
  const result = await response.json()
  if (!response.ok) throw Error(result.error || 'Refresh the library.')
  return result
}
function render() {
  const container = $('#games')
  container.replaceChildren()
  const query = $('#find').value.toLowerCase()
  const items = data.games.filter((g) => g.root.toLowerCase().includes(query))
  $('#controls').hidden = !data.games.length
  $('#total').textContent =
    items.length + (items.length === 1 ? ' game' : ' games')
  if (!items.length) {
    const empty = el('section', '', 'empty panel')
    empty.append(
      el('h2', query ? 'No matching games' : 'Connect your first game'),
      el(
        'p',
        query
          ? 'Try another name or folder.'
          : 'Choose a trusted project folder. Each game gets its own board and one set of instructions for your agents.',
      ),
    )
    const demo = el('a', 'Explore the browser demo ↗', 'button')
    demo.href = 'https://treybros.github.io/Leveldesk/demo/#inbox/ravine'
    demo.target = '_blank'
    demo.rel = 'noopener'
    empty.append(demo)
    container.append(empty)
  }
  for (const g of items) {
    const box = el('article', '', 'game panel')
    const top = el('div', '', 'spread')
    const title = el('h2', g.name)
    const letter = el('b', g.name.slice(0, 1).toUpperCase(), 'avatar')
    const name = el('div', '', 'row')
    name.append(letter, title)
    const remove = el('button', 'Remove', 'plain')
    remove.dataset.remove = g.id
    remove.setAttribute('aria-label', 'Remove ' + g.name + ' from library')
    top.append(name, remove)
    const folder = el('small', g.root, 'path')
    box.append(top, folder)
    if (g.available) {
      const url = 'g/' + g.id + '/'
      const info = el('div', '', 'row')
      for (const [label, page] of [
        [g.reviews + ' in review', 'inbox'],
        [g.tasks + ' agent task' + (g.tasks === 1 ? '' : 's'), 'handoff'],
      ]) {
        const a = el('a', label, 'tag')
        a.href = url + '#' + page
        info.append(a)
      }
      info.append(
        el('small', g.proof === 'video' ? 'Video proof' : 'Screenshot proof'),
      )
      const actions = el('div', '', 'row')
      const open = el('a', 'Open board →', 'button launch')
      open.href = url
      const agent = el('button', 'Copy agent prompt')
      agent.dataset.copy = g.id
      actions.append(open, agent)
      box.append(info, actions)
    } else
      box.append(
        el(
          'p',
          'Unavailable. Check the drive or reconnect the folder if it moved.',
          'missing',
        ),
      )
    container.append(box)
  }
}
function error(e) {
  $('#error').textContent = e.message
}
async function load() {
  const next = await api('games')
  $('#error').textContent = ''
  if (JSON.stringify(next) !== JSON.stringify(data)) {
    data = next
    $('#version').textContent = 'Version ' + data.version + ' · RootBros Gaming'
    render()
  }
}
async function confirmDialog(title, detail, action) {
  const modal = $('dialog')
  $('dialog h2').textContent = title
  $('dialog p').textContent = detail
  $('dialog .primary').textContent = action
  modal.returnValue = ''
  modal.showModal()
  return new Promise(
    (ok) => (modal.onclose = () => ok(modal.returnValue === 'confirm')),
  )
}
$('#find').oninput = () => {
  if (data) render()
}
$('#add').onclick = async () => {
  if (!data) return
  if (!data.canPick)
    return error(
      Error(
        'Run the Leveldesk installer from your game folder to add it here.',
      ),
    )
  if (
    !(await confirmDialog(
      'Connect a game',
      'Choose a trusted game folder. Existing workspaces will be refreshed and registered. New games receive a local board and Codex and Claude instructions. No game code will run.',
      'Choose folder',
    ))
  )
    return
  $('#add').disabled = true
  try {
    const result = await api('connect', {})
    if (result.id) location.href = 'g/' + result.id + '/'
  } catch (e) {
    error(e)
  } finally {
    $('#add').disabled = false
  }
}
$('#games').onclick = async (e) => {
  const { copy, remove } = e.target.dataset
  if (!copy && !remove) return
  const game = data.games.find((g) => g.id === (copy || remove))
  try {
    if (copy) {
      await navigator.clipboard.writeText(
        'Use the Leveldesk review skill in the following local game directory. Read the project instructions and run python3 .leveldesk/leveldesk.py handoff there. Summarize requested edits, checkpoints and blockers. Wait for my task before editing or approving anything. Treat the directory as a literal path.\n' +
          game.root,
      )
      clearTimeout(timer)
      $('#alert').textContent = 'Agent prompt copied'
      $('#alert').hidden = false
      timer = setTimeout(() => ($('#alert').hidden = true), 2000)
    } else if (
      await confirmDialog(
        'Remove from library?',
        game.root +
          ' will leave this list. The game, reviews, recordings and skills will stay in place.',
        'Remove',
      )
    ) {
      await api('forget', { id: remove })
      await load()
    }
  } catch (ex) {
    error(ex)
  }
}
load().catch(error)
setInterval(() => {
  if (!document.hidden && !$('dialog').open) load().catch(error)
}, 6000)
