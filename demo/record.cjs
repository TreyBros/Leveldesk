// Optional development capture. Requires Playwright, Chrome and ffmpeg.
const { chromium } = require('playwright'),
  { spawn } = require('node:child_process'),
  { once } = require('node:events')
const { pathToFileURL } = require('node:url'),
  fs = require('node:fs')
;(async () => {
  const b = await chromium.launch({ channel: 'chrome' }),
    p = await b.newPage()
  try {
    for (let k = 0; k < 4; k++) {
      await p.goto(
        pathToFileURL(__dirname + '/index.html') + '?capture=1&shot=' + k,
      )
      const shot = async (t) =>
        Buffer.from(
          await p.evaluate((t) => {
            draw(t)
            return canvas.toDataURL().split(',')[1]
          }, t),
          'base64',
        )
      fs.writeFileSync(
        __dirname + '/scene' + k + '.png',
        await shot([2.65, 4.6, 1.28, 3.28][k]),
      )
      if (k) continue
      const proc = spawn(
        'ffmpeg',
        [
          '-v',
          'error',
          '-y',
          '-f',
          'image2pipe',
          '-r',
          '24',
          '-i',
          '-',
          '-vf',
          'scale=960:540:flags=neighbor,format=yuv420p',
          '-c:v',
          'libx264',
          '-crf',
          '16',
          '-movflags',
          '+faststart',
          __dirname + '/crossing.mp4',
        ],
        { stdio: ['pipe', 'inherit', 'inherit'] },
      )
      for (let i = 0; i < 192; i++)
        if (!proc.stdin.write(await shot(i / 24)))
          await once(proc.stdin, 'drain')
      proc.stdin.end()
      if ((await once(proc, 'exit'))[0]) throw Error('Encoding failed')
    }
  } finally {
    await b.close()
  }
})()
