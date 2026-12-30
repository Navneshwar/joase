/// <reference lib="dom" />
import { readFileSync, writeFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { expect, test, type Page } from '@playwright/test'

const web = process.env.JOASE_WEB, file = resolve(web ?? '', 'app/sw.js')
const ready = (page: Page) => expect(page.getByRole('navigation', { name: 'Main' })).toBeVisible({ timeout: 60_000 })

test('a new version waits until the button in Settings is pressed', async ({ page }) => {
  test.setTimeout(240_000)
  test.skip(!web, 'only the browser version updates this way')
  const old = readFileSync(file, 'utf8')
  try {
    await page.goto('./')
    await ready(page)
    writeFileSync(file, old.replace(/VERSION = '[^']+'/, "VERSION = 'newer'"))
    await page.reload()
    await ready(page)
    // Time enough for the browser to find the new file by itself.
    await page.evaluate(async () => { await (await navigator.serviceWorker.getRegistration())!.update().catch(() => {}) })
    await page.waitForTimeout(3000)
    await page.reload()
    await ready(page)
    expect(await page.evaluate(() => caches.has('newer')), 'nothing happens by itself').toBe(false)

    await page.getByRole('navigation', { name: 'Main' }).getByRole('button', { name: 'Settings' }).click()
    // The worst moment: the browser itself has just begun to look.
    await page.evaluate(() => { void navigator.serviceWorker.getRegistration().then(r => r!.update()).catch(() => {}) })
    await page.getByRole('button', { name: 'Update JOASE' }).click()
    // The page opens again by itself. If it does not, the message shows what it says instead.
    const now = () => page.evaluate(async () => `${(await caches.keys()).sort()} | ${document.querySelector('fieldset [role=status]')?.textContent ?? 'opened again'}`).catch(() => 'opening')
    await expect.poll(now, { timeout: 150_000 }).toBe('newer,update-only-by-button | opened again')
    await ready(page)

    await page.getByRole('navigation', { name: 'Main' }).getByRole('button', { name: 'Settings' }).click()
    await page.getByRole('button', { name: 'Update JOASE' }).click()
    await expect(page.getByText('You have the newest version')).toBeVisible()
  } finally { writeFileSync(file, old) }
})
