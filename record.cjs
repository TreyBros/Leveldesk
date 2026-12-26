// One isolated page. Never attach to a user's browser, desktop or microphone.
const path = require('node:path')
const fs = require('node:fs')
const [url, mode, seconds, dir] = process.argv.slice(2)
async function record() {
  let chromium
  try {
    chromium = require(
      require.resolve('playwright', { paths: [process.cwd(), __dirname] }),
    ).chromium
  } catch {
    throw Error(
      'Web capture needs Playwright. See the capture setup in GUIDE.md.',
    )
  }
  const target = new URL(url)
  if (!['127.0.0.1', 'localhost', '[::1]'].includes(target.hostname))
    throw Error('Use a loopback game URL')
  const browser = await chromium.launch()
  try {
    const viewport = { width: 1280, height: 720 }
    const video = mode === 'video'
    const context = await browser.newContext({
      viewport,
      acceptDownloads: false,
      serviceWorkers: 'block',
      ...(video ? { recordVideo: { dir, size: viewport } } : {}),
    })
    await context.route('**/*', (route) => {
      const u = new URL(route.request().url())
      return ['data:', 'blob:'].includes(u.protocol) ||
        u.origin === target.origin
        ? route.continue()
        : route.abort()
    })
    const page = await context.newPage()
    const errors = []
    page.on('pageerror', (e) => errors.push(e.message))
    const response = await page.goto(url, { timeout: 20000 })
    if (!response?.ok()) throw Error('Replay page failed to load')
    const file = page.video()
    if (video) {
      const start = Date.now()
      const first = await page.screenshot()
      let changed = false
      for (let step = 1; step <= 5; step++) {
        await page.waitForTimeout(
          Math.max(0, start + Number(seconds) * 200 * step - Date.now()),
        )
        if (!changed) changed = !(await page.screenshot()).equals(first)
      }
      if (!changed)
        throw Error(
          'No visible motion detected. Use a replay that shows the change.',
        )
    } else {
      await page.waitForTimeout(Number(seconds) * 1000)
      await page.screenshot({ path: path.join(dir, 'take.png') })
    }
    if (errors.length) throw Error('Replay page error: ' + errors[0])
    await context.close()
    if (video) fs.renameSync(await file.path(), path.join(dir, 'take.webm'))
  } finally {
    await browser.close()
  }
}
record().catch((e) => {
  console.error(e.message)
  process.exitCode = 1
})
