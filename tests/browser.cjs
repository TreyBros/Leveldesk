// Optional integration check using an isolated copy. Never edits the live demo.
const { chromium } = require('playwright')
const assert = require('node:assert/strict')
const fs = require('node:fs'),
  path = require('node:path'),
  os = require('node:os')
const { execFileSync, spawn } = require('node:child_process')
const kit = path.resolve(__dirname, '..'),
  python = process.env.PYTHON || 'python3'
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'game-test-'))
const exe = path.join(tmp, '.leveldesk', 'leveldesk.py')
const cli = (...args) =>
  execFileSync(python, [exe, ...args], { encoding: 'utf8' })
let server, chrome
;(async () => {
  try {
    fs.writeFileSync(path.join(tmp, 'demo.uproject'), '{}')
    execFileSync(python, [
      path.join(kit, 'leveldesk.py'),
      'attach',
      tmp,
      '--no-open',
      '--no-desktop',
    ])
    assert.equal(JSON.parse(cli('scan')).engine, 'Unreal')
    server = spawn(python, [exe, 'serve', '--port', '0'])
    const addr = await new Promise((resolve, reject) => {
      server.stdout.once('data', (buf) =>
        resolve(buf.toString().match(/http:\S+/)[0]),
      )
      server.once('exit', (code) => reject(Error('Server exited ' + code)))
    })
    chrome = await chromium.launch({ channel: 'chrome' })
    const p = await chrome.newPage({ viewport: { width: 1366, height: 820 } })
    const errors = []
    p.on('pageerror', (e) => errors.push(e.message))
    p.setDefaultTimeout(4000)
    const click = async (s) => p.locator(s).first().click()
    const confirm = async () => {
      await click('dialog .primary')
      await p.waitForSelector('dialog', { state: 'hidden' })
    }
    const open = async (tab) => {
      await click('nav a[href="#' + tab + '"]')
      await p.waitForSelector('nav a.current[href="#' + tab + '"]')
    }
    await p.goto(addr)
    await p.waitForSelector('.empty')
    await click('[data-do="idea"]')
    await p.fill('dialog [name=title]', 'Test <welcome> & intro')
    await p.fill('dialog textarea', 'A plan')
    await confirm()
    await click('[data-do="approve"]')
    await confirm()
    assert.equal(JSON.parse(cli('status'))[0].state, 'approved')
    assert.equal(JSON.parse(cli('notes')).draft.length, 0)
    const id = JSON.parse(cli('status'))[0].id
    const capture = path.join(kit, 'demo', 'crossing.mp4')
    cli(
      'submit',
      id,
      '--rev',
      '2',
      '--stage',
      'built',
      '--note',
      'Implemented',
      '--media',
      capture,
      '--track',
      'main',
      '--order',
      '10',
      '--release',
      'Improved tutorial',
    )
    await p.waitForSelector('.viewer video', { timeout: 9000 })
    await click('[data-do="play"]')
    await p.waitForFunction(
      () => document.querySelector('video[controls]').currentTime > 0.2,
    )
    await p.locator('.viewer>.proof video').evaluate((v) => {
      v.pause()
      v.currentTime = 3.7
    })
    await click('[data-do="changes"]')
    await p.fill('dialog textarea', 'Try a softer landing')
    await confirm()
    const note = JSON.parse(cli('feedback'))[0].open[0]
    assert.equal(note.second, 3.7)
    await open('feedback')
    await click('[data-do^="seek:"]')
    await p.waitForFunction(
      () => document.querySelector('dialog video').currentTime >= 3.6,
    )
    await click('dialog [data-do="close"]')
    cli(
      'submit',
      id,
      '--rev',
      '4',
      '--note',
      'Retested landing',
      '--addresses',
      '4',
      '--media',
      capture,
    )
    await p.reload()
    await open('inbox')
    await click('[data-do="approve"]')
    await confirm()
    assert.equal(await p.locator('.queue').count(), 0)
    await open('journey')
    assert.equal(await p.locator('.queue').count(), 1)
    await open('feedback')
    await click('a[href="#feedback//fixed"]')
    await p.waitForSelector('.queue')
    await open('notes')
    await click('[data-do="archive"]')
    await p.fill('[name=tag]', '1.0')
    await confirm()
    assert.equal(
      JSON.parse(cli('notes')).releases[0].items[0].text,
      'Improved tutorial',
    )
    for (const width of [390, 768, 1366]) {
      await p.setViewportSize({ width, height: 820 })
      for (const key of [
        'notes',
        'library',
        'project',
        'journey',
        'history',
        'feedback',
        'inbox',
      ]) {
        await open(key)
        assert.equal(
          await p.evaluate(() => document.documentElement.scrollWidth),
          width,
          key + ' overflow at ' + width,
        )
      }
    }
    assert.deepEqual(errors, [])
    console.log(
      'PASS: attach, approval, live update, timed video feedback, resubmission, release archive, 3 layouts',
    )
  } finally {
    await chrome?.close()
    server?.kill()
    fs.rmSync(tmp, { recursive: true, force: true })
  }
})()
