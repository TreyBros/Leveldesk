// Two projects connected by the packaged installer. The launcher runs independently.
const { chromium } = require('playwright')
const { execFileSync, spawn } = require('node:child_process')
const path = require('node:path'),
  fs = require('node:fs'),
  os = require('node:os')
const assert = require('node:assert/strict')
const root = path.resolve(__dirname, '..'),
  python = process.env.PYTHON || 'python3'
const tmp = fs.realpathSync(fs.mkdtempSync(path.join(os.tmpdir(), 'games ')))
const env = {
  ...process.env,
  LEVELDESK_HOME: path.join(tmp, 'runtime'),
  LEVELDESK_DESKTOP: path.join(tmp, 'Desktop'),
}
const a = path.join(tmp, 'First', 'My Game'),
  b = path.join(tmp, 'Second', 'My Game')
const cli = (...args) =>
  execFileSync(python, args, { cwd: tmp, env, encoding: 'utf8' })
let proc, browser
;(async () => {
  try {
    for (const folder of [a, b]) {
      fs.mkdirSync(folder, { recursive: true })
      cli(path.join(root, 'dist/leveldesk.pyz'), folder, '--no-open')
    }
    const run = (folder, ...args) =>
      cli(path.join(folder, '.leveldesk/leveldesk.py'), ...args)
    run(
      a,
      'submit',
      'landing',
      '--title',
      'Ravine landing',
      '--summary',
      'Check the landing',
      '--rev',
      '0',
      '--media',
      path.join(root, 'demo/crossing.mp4'),
    )
    run(
      b,
      'submit',
      'landing',
      '--title',
      'Practice',
      '--summary',
      'Try it',
      '--rev',
      '0',
      '--stage',
      'plan',
    )
    proc = spawn(
      python,
      [
        path.join(tmp, 'runtime/launcher/leveldesk.py'),
        'games',
        '--port',
        '0',
        '--no-open',
      ],
      { cwd: tmp, env },
    )
    const url = await new Promise((ok, fail) => {
      proc.stdout.once('data', (b) => ok(b.toString().match(/http:\S+/)[0]))
      proc.once('exit', (code) => fail(Error('Server stopped ' + code)))
    })
    browser = await chromium.launch()
    const p = await browser.newPage({
      permissions: ['clipboard-read', 'clipboard-write'],
    })
    p.setDefaultTimeout(6500)
    const errors = []
    p.on('pageerror', (e) => errors.push(e.message))
    await p.goto(url)
    await p.waitForSelector('.game')
    assert.equal(await p.locator('.game').count(), 2)
    for (const width of [320, 390, 768, 1440]) {
      await p.setViewportSize({ width, height: 880 })
      assert(
        await p.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      )
    }
    const pick = (name) => p.locator('.game').filter({ hasText: name })
    const wrong = await pick('Second').locator('.launch').getAttribute('href')
    await pick('First').locator('.launch').click()
    await p.click('[data-do=play]')
    await p.waitForFunction(
      () => document.querySelector('video[controls]')?.currentTime > 0.2,
    )
    const asset = await p.locator('.viewer>.proof video').evaluate((v) => {
      v.pause()
      return v.getAttribute('src')
    })
    assert.equal((await p.request.get(url + wrong + asset)).status(), 404)
    await p.click('[data-do=changes]')
    await p.fill('dialog textarea', 'Adjust the landing.')
    await p.click('dialog .primary')
    await p.waitForSelector('dialog', { state: 'hidden' })
    const card = JSON.parse(run(a, 'handoff', 'landing'))
    assert.equal(card.feedback[0].number, 2)
    assert.equal(JSON.parse(run(b, 'show', 'landing')).rev, 1)
    run(
      a,
      'checkpoint',
      'landing',
      '--rev',
      '2',
      '--by',
      'Codex',
      '--done',
      'Retimed jump',
      '--next',
      'Verify gamepad',
    )
    await p.reload()
    await p.click('a[href="#handoff"]')
    await p.waitForSelector('.dispatch')
    assert.match(await p.textContent('.intro'), /Verify gamepad/)
    await p.click('[data-do=brief]')
    await p.waitForSelector('#alert:not([hidden])')
    const prompt = await p.evaluate(() => navigator.clipboard.readText())
    assert(prompt.includes(a) && prompt.includes('handoff landing'))
    // Second agent uses an absolute path from another working directory.
    const second = JSON.parse(run(a, 'handoff', 'landing'))
    assert.equal(second.card.checkpoint.by, 'Codex')
    run(
      a,
      'submit',
      'landing',
      '--rev',
      String(second.card.rev),
      '--note',
      'Gamepad tested',
      '--checks',
      'Recorded',
      '--addresses',
      '2',
      '--media',
      path.join(root, 'demo/crossing.mp4'),
    )
    assert.equal(JSON.parse(run(a, 'handoff')).queue.length, 0)
    await p.click('a.logo')
    await pick('Second').locator('[data-remove]').click()
    await p.click('dialog .primary')
    await p.waitForFunction(
      () => document.querySelectorAll('.game').length === 1,
    )
    assert.equal(JSON.parse(run(b, 'show', 'landing')).rev, 1)
    assert.deepEqual(errors, [])
    console.log(
      'PASS · separate boards and proof, 4 widths, two-agent handoff, local removal',
    )
  } finally {
    await browser?.close()
    proc?.kill()
    fs.rmSync(tmp, { recursive: true, force: true })
  }
})()
