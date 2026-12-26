// Optional end-to-end check. Build dist/leveldesk.pyz first.
const assert = require('node:assert/strict')
const path = require('node:path'),
  os = require('node:os'),
  fs = require('node:fs')
const { spawn, execFileSync } = require('node:child_process')
const { chromium } = require('playwright')
const root = path.resolve(__dirname, '..')
const game = fs.mkdtempSync(path.join(os.tmpdir(), 'proof game '))
const python = process.env.PYTHON || 'python3'
const cli = (...args) =>
  execFileSync(python, ['.leveldesk/leveldesk.py', ...args], {
    cwd: game,
    encoding: 'utf8',
  })
const servers = []
async function start(...args) {
  const proc = spawn(python, ['-u', ...args], { cwd: game })
  servers.push(proc)
  const line = await new Promise((ok, fail) => {
    proc.stdout.once('data', (b) => ok(b.toString()))
    proc.once('exit', (code) => fail(Error('Server exited ' + code)))
  })
  return line.match(/http:\/\/127\.0\.0\.1:\d+\//)[0]
}
let browser
;(async () => {
  try {
    const install = () =>
      execFileSync(
        python,
        [
          path.join(root, 'dist/leveldesk.pyz'),
          '.',
          '--no-open',
          '--no-desktop',
        ],
        { cwd: game },
      )
    install()
    const url = await start(
      '-m',
      'http.server',
      '0',
      '--bind',
      '127.0.0.1',
      '--directory',
      path.join(root, 'demo'),
    )
    const addr = await start('.leveldesk/leveldesk.py', 'serve', '--port', '0')
    assert.equal(JSON.parse(cli('proof')).mode, 'video')
    cli(
      'submit',
      'jump',
      '--rev',
      '0',
      '--title',
      'Ravine landing',
      '--area',
      'Movement',
      '--summary',
      'Watch the courier clear the gap and kick up dust on landing.',
      '--url',
      url,
      '--seconds',
      '5',
    )
    const first = JSON.parse(cli('show', 'jump'))
    assert.match(first.media, /\.webm$/)
    browser = await chromium.launch()
    const p = await browser.newPage({ viewport: { width: 1366, height: 900 } })
    p.setDefaultTimeout(6000)
    await p.goto(addr)
    await p.click('[data-do=play]')
    await p.waitForFunction(
      () => document.querySelector('video[controls]')?.currentTime > 1.8,
    )
    await p.locator('.viewer>.proof video').evaluate((v) => v.pause())
    async function save(name) {
      if (process.env.PROOF_SHOTS)
        await p.screenshot({ path: path.join(root, 'dist', name + '.png') })
    }
    await save('video-proof')
    await p.click('#proof-mode')
    await save('proof-toggle')
    for (const width of [320, 390, 768, 1366]) {
      await p.setViewportSize({ width, height: 844 })
      assert(
        await p.evaluate(
          () =>
            document.documentElement.scrollWidth <= innerWidth &&
            document.querySelector('dialog').scrollWidth <=
              document.querySelector('dialog').clientWidth,
        ),
        'overflow at ' + width,
      )
    }
    await p.check('input[value=image]')
    await p.click('dialog .primary')
    await p.waitForSelector('dialog', { state: 'hidden' })
    assert(
      await p
        .locator('.viewer>.proof video')
        .evaluate((v) => v.paused && v.currentTime > 1.8),
    )
    install()
    assert.equal(JSON.parse(cli('proof')).mode, 'image')
    cli(
      'submit',
      'jump',
      '--rev',
      '1',
      '--note',
      'Check the new twilight palette.',
      '--url',
      url + '?shot=1',
      '--seconds',
      '2.6',
      '--summary',
      'The courier stands out against the brighter sky.',
    )
    const next = JSON.parse(cli('show', 'jump'))
    assert.match(next.media, /\.png$/)
    assert.equal(next.events[0].data.media, first.media)
    await p.reload()
    await p.waitForSelector('.viewer>.proof img')
    assert(
      await p
        .locator('.viewer>.proof img')
        .evaluate((img) => img.naturalWidth === 1280),
    )
    await save('image-proof')
    cli(
      'submit',
      'jump',
      '--rev',
      '2',
      '--note',
      'Testing a different camera.',
      '--blocked',
      'Engine unavailable',
    )
    await p.reload()
    await p.waitForSelector('.viewer .missing')
    assert.equal(await p.locator('[data-do=approve]').count(), 0)
    cli('doctor')
    console.log(
      'PASS · packaged install, recorded replay, playback, 4 layouts, preference, upgrade, screenshot, history, blocked review',
    )
  } finally {
    await browser?.close()
    servers.forEach((s) => s.kill())
    fs.rmSync(game, { recursive: true, force: true })
  }
})()
