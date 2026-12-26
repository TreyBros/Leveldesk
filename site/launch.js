const clip = document.querySelector('video')
if (!matchMedia('(prefers-reduced-motion: reduce)').matches)
  clip.play().catch(() => {})
const copy = document.querySelector('[data-copy]')
copy.onclick = async () => {
  const prompt = document.getElementById(copy.dataset.copy)
  try {
    await navigator.clipboard.writeText(prompt.innerText)
    copy.textContent = 'Prompt copied'
  } catch {
    const range = document.createRange()
    range.selectNodeContents(prompt)
    getSelection().removeAllRanges()
    getSelection().addRange(range)
    copy.textContent = 'Select Copy for the highlighted text'
  }
}
const share = document.querySelector('[data-share]')
share.onclick = async () => {
  const url = new URL('demo/#inbox/ravine', location.href).href
  try {
    await navigator.clipboard.writeText(url)
    share.textContent = 'Demo link copied'
  } catch {
    window.prompt('Copy the demo link', url)
  }
}
