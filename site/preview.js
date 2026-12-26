// The hosted playground has no backend. Everything is discarded when the tab reloads.
;(() => {
  const board = window.sampleBoard
  const project = window.sampleProject
  window.leveldeskPreview = (path, action) => {
    if (path === 'project') return project
    if (path === 'board') return structuredClone(board)
    const { id, rev, note = '', state, second } = action
    const at = new Date().toISOString()
    if (action.action === 'proof') board.proof = action.mode
    else if (action.action === 'submit') {
      const data = {
        area: 'Gameplay',
        requires: [],
        order: 0,
        track: 'none',
        checks: '',
        source: '',
        media: '',
        unlock: '',
        outcome: '',
        release: '',
        ...action.data,
      }
      if (!data.title.trim() || !data.summary.trim())
        throw Error('Enter a title and idea')
      board.cards.push({
        ...data,
        id,
        rev: 1,
        updated: at,
        state: 'pending',
        version: 1,
        open: [],
        events: [
          { kind: 'submit', data, addresses: [], version: 1, at, note: '' },
        ],
      })
    } else if (action.action === 'archive') {
      const tag = action.tag.trim()
      if (!tag || board.releases.some((r) => r.tag === tag))
        throw Error('Use a new release label')
      board.releases.push({ at, tag, items: board.draft })
    } else {
      const item = board.cards.find((c) => c.id === id)
      if (!item || rev !== item.rev) throw Error('Select the current version')
      if ((state === 'changes' || action.action === 'note') && !note.trim())
        throw Error('Enter your feedback')
      const event = {
        kind: action.action,
        version: item.version,
        at,
        state,
        note,
        second,
      }
      item.events.push(event)
      item.rev++
      item.updated = at
      if (state) item.state = state
      if (note) item.open.push({ ...event, number: item.rev })
      if (
        state === 'discarded' ||
        (state === 'approved' && item.stage === 'built')
      )
        item.checkpoint = null
      item.handoff =
        item.state === 'discarded'
          ? null
          : item.checkpoint
            ? 'resume'
            : item.state === 'changes' ||
                item.open.some((e) => e.state === 'changes')
              ? 'edits'
              : item.open.length
                ? 'note'
                : item.stage === 'plan' && item.state === 'approved'
                  ? 'approved idea'
                  : null
    }
    board.draft = board.cards
      .filter(
        (c) =>
          c.state === 'approved' &&
          c.stage === 'built' &&
          c.release &&
          !board.releases.some((r) =>
            r.items.some((i) => i.id === c.id && i.version === c.version),
          ),
      )
      .map((c) => ({ id: c.id, version: c.version, text: c.release }))
    return structuredClone(board)
  }
})()
