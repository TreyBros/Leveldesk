// An original deterministic canvas scene for practicing evidence capture.
const canvas = document.querySelector('canvas'),
  g = canvas.getContext('2d')
const variant = Number(new URLSearchParams(location.search).get('shot') || 0)
const modes = [
  ['#34336f', '#b76c9d', '#ffac75', '#ffdf95', '#16142c'],
  ['#132950', '#247e92', '#69bea5', '#ebfdbb', '#0c192b'],
  ['#20174c', '#68499c', '#ec7084', '#ffc884', '#17102b'],
  ['#181946', '#48569b', '#8c85be', '#cef4ff', '#0b1531'],
]
const [night, mid, sky, lit, ink] = modes[variant]
const R = (x, y, w, h, c) => {
  g.fillStyle = c
  g.fillRect(Math.floor(x), Math.floor(y), Math.ceil(w), Math.ceil(h))
}
function disc(x, y, r, c) {
  for (let h = -r; h <= r; h++) {
    const w = Math.round(Math.sqrt(r * r - h * h))
    R(x - w, y + h, 2 * w + 1, 1, c)
  }
}
function glow(x, y, r, c) {
  const q = g.createRadialGradient(x, y, 0, x, y, r)
  q.addColorStop(0, c + 'bb')
  q.addColorStop(1, c + '00')
  R(x - r, y - r, r * 2, r * 2, q)
}
let s = 123
function rnd() {
  s = (Math.imul(s, 1664525) + 1013904223) >>> 0
  return s / 4294967296
}
function pine(x, y, h, c) {
  R(x - 1, y - h, 2, h, c)
  for (let i = 0; i < 6; i++) {
    let a = h * (i + 1) * 0.03
    for (let j = 0; j < h * 0.21; j++) {
      let w = Math.floor((a * j) / (h * 0.21))
      R(x - w, y - h + i * h * 0.124 + j, w * 2 + 1, 2, c)
    }
  }
}
function tower(x, y, k, c) {
  R(x - 9 * k, y - 53 * k, 18 * k, 53 * k, c)
  for (let i = 0; i < 4; i++)
    R(x - 11 * k, y - (i * 11 + 15) * k, 22 * k, 2 * k, c)
  R(x - 12 * k, y - 58 * k, 24 * k, 7 * k, c)
  R(x - 8 * k, y - 56 * k, 16 * k, 4 * k, lit)
  for (let i = -1; i < 2; i++) R(x + i * 6 * k, y - 57 * k, k, 6 * k, c)
  for (let i = 0; i < 15; i++)
    R(x - (15 - i) * k, y - 58 * k - i * k, (30 - i * 2) * k, k, c)
  R(x, y - 81 * k, 1, 10 * k, c)
  R(x, y - 81 * k, 9 * k, 3 * k, '#fc7650')
}
function terrain(x, w, y) {
  R(x, y, w, 110, ink)
  for (let i = 0; i < w; i += 5) {
    const top = y + rnd() * 5
    R(x + i, top, 5, rnd() * 40 + 6, mid + '3b')
    R(x + i, y - 2, 5, rnd() * 5 + 3, '#45615e')
    R(x + i, y - 3, 5, 1 + rnd() * 2, '#9bb35f')
    if (rnd() < 0.53) R(x + i, top, 2, 10 + rnd() * 33, '#47765c')
    for (let j = 0; j < 3; j++)
      R(x + i + j, y - 3 - rnd() * 5, 1, 3 + rnd() * 5, '#7a9c5a')
    if (rnd() < 0.18) R(x + i, y - 7, 2, 2, lit)
  }
}
function courier(x, y, t, flying) {
  const phase = t * 12
  for (let i = 0; i < 23; i++)
    R(
      x - i - 3,
      y - 11 + Math.sin(phase * 0.62 + i * 0.24) * 2,
      2,
      i > 18 ? 2 : 4,
      '#ff633e',
    )
  R(x - 5, y - 15, 10, 12, ink)
  R(x - 4, y - 14, 8, 7, '#61bfab')
  R(x - 6, y - 22, 12, 11, '#ff9342')
  R(x - 4, y - 24, 7, 2, lit)
  R(x - 5, y - 22, 8, 3, '#ffd657')
  R(x - 2, y - 20, 9, 7, ink)
  R(x + 1, y - 19, 2, 3, '#f9ffcc')
  R(x + 5, y - 19, 1, 3, '#f9ffcc')
  R(x - 6, y - 13, 12, 3, '#ff633e')
  R(x - 8, y - 10, 5, 6, '#a05545')
  const foot = flying ? 4 : Math.sin(phase) * 4
  for (let d of [-1, 1]) {
    R(x + d * foot - 2, y - 6, 4, 4, ink)
    R(x + d * foot - 1, y - 3, 5, 2, '#a75b51')
  }
}
function draw(time) {
  const t = time % 8
  s = 59
  const grad = g.createLinearGradient(0, 0, 0, 190)
  grad.addColorStop(0, night)
  grad.addColorStop(0.57, mid)
  grad.addColorStop(0.99, sky)
  R(0, 0, 480, 270, grad)
  for (let i = 0; i < 78; i++) R(rnd() * 480, rnd() * 86, 1, 1, '#fff8d2a8')
  glow(301, 77, 106, lit)
  disc(301, 77, 39, lit)
  for (let i = 0; i < 31; i++) {
    let x = ((rnd() * 550 + t * 2) % 550) - 36,
      y = 35 + rnd() * 95,
      w = 10 + rnd() * 56
    for (let j = 0; j < 4; j++)
      R(x + rnd() * 28, y + j * 2, w * (1 - j / 6), 2, sky + '73')
  }
  for (let i = 0; i < 3; i++) {
    const color = [night + '52', night + '88', night + 'ca'][i]
    for (let x = 0; x < 480; x++) {
      const u = x + t * (0.3 + i * 0.3)
      const y =
        121 +
        24 * i +
        Math.cos(u * 0.029 + i) * 24 +
        Math.sin(u * 0.067) * 9 +
        Math.sin(0.14 * u + i) * 4 +
        rnd() * 3
      R(x, y, 1, 218 - y, color)
    }
  }
  tower(378, 142, 1.1, night)
  for (let x = 0; x < 480; x++) {
    let y = 190 + Math.sin(x * 0.025) * 19 + Math.cos(x * 0.06) * 6
    R(x, y, 1, 80, ink + 'a5')
    if (x % 5 === 0) pine(x, y + 2, rnd() * 25 + 12, ink + 'a5')
  }
  const water = g.createLinearGradient(0, 208, 0, 270)
  water.addColorStop(0, mid)
  water.addColorStop(1, night)
  R(0, 208, 480, 62, water)
  for (let j = 0; j < 150; j++) {
    let x = 190 + rnd() * 130
    R(
      x + Math.sin(t * 2 + j) * 4,
      208 + rnd() * 60,
      2 + rnd() * 9,
      1,
      x > 275 ? lit + '77' : sky + '41',
    )
  }
  for (let j = 0; j < 18; j++) {
    let x = rnd() * 130
    pine(x, 201, 36 + rnd() * 94, ink + 'c7')
    pine(490 - x * 0.6, 177, 35 + rnd() * 106, ink + 'bc')
  }
  for (let i = 0; i < 7; i++) {
    let x = i * 19
    pine(x, 196, 72 + rnd() * 119, ink)
    pine(485 - x * 0.65, 173, 66 + rnd() * 92, ink)
  }
  terrain(-3, 197, 198)
  terrain(276, 210, 179)
  for (let i = 0; i < 14; i++) {
    let o = 326 + i * 4
    R(o, 171 - i * 0.5, 3, 9 + i * 0.5, ink)
  }
  R(357, 133, 3, 41, ink)
  R(345, 137, 19, 3, ink)
  R(346, 139, 1, 6, ink)
  R(343, 144, 7, 10, ink)
  R(344, 145, 5, 7, '#ffb641')
  glow(346, 148, 23, '#ffc54c')
  for (let i = 0; i < 44; i++) {
    const x = rnd() * 480,
      y = 134 + rnd() * 100
    const yy = y + Math.sin(t * 1.8 + i) * 4
    glow(x, yy, 4, lit)
    R(x, yy, 1, 1, lit)
  }
  const u = Math.min(1, Math.max(0, (t - 1.65) / 2.0)),
    x =
      t < 1.65
        ? 92 + t * 57
        : t < 3.65
          ? 186 + u * 103
          : Math.min(404, 289 + (t - 3.65) * 47)
  const y =
    195 -
    19 * u -
    Math.sin(u * Math.PI) * 58 +
    (u === 1 && t >= 6.2 ? 0 : Math.sin(t * 12))
  if (t > 1.55 && t < 2.25)
    for (let i = 0; i < 12; i++)
      R(185 - (t - 1.55) * rnd() * 40, 190 - rnd() * 7, 2, 2, lit)
  if (u > 0 && u < 1)
    for (let i = 0; i < 9; i++)
      R(x - 15 - rnd() * 24, y - 8 + rnd() * 10, 2, 1, lit)
  if (t > 3.65 && t < 4.08)
    for (let i = 0; i < 15; i++)
      R(
        289 + (t - 3.65) * 100 * (rnd() - 0.5),
        174 - rnd() * 5,
        3,
        2,
        '#fbe1b8',
      )
  courier(x, y, t, u > 0 && u < 1)
  for (let i = 0; i < 3; i++) {
    const x = 16 + i * 15
    for (let [j, a] of [
      '0110110',
      '1111111',
      '1111111',
      '0111110',
      '0011100',
      '0001000',
    ].entries())
      for (let k = 0; k < 7; k++)
        if (a[k] == '1') R(x + k * 1.6, 16 + j * 1.6, 1.6, 1.6, '#ff704c')
  }
  R(403, 13, 62, 19, ink + 'aa')
  disc(415, 22, 4, '#fac456')
  R(414, 19, 2, 5, '#fff4b5')
  g.font = 'bold 11px monospace'
  g.fillStyle = '#fff3cf'
  g.fillText('0' + (t > 5 ? '19' : '18'), 432, 26)
}
let paused = new URLSearchParams(location.search).has('capture'),
  time = 0,
  last = 0
function frame(ms) {
  if (!paused) {
    time += (ms - last) / 1000
    draw(time)
  }
  last = ms
  requestAnimationFrame(frame)
}
document.onkeydown = (e) => {
  if (e.code == 'Space') paused = !paused
  if (e.code == 'KeyR') {
    time = 0
    draw(time)
  }
}
draw(0)
requestAnimationFrame(frame)
