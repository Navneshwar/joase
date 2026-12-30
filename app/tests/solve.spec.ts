import { expect, test, type Page } from '@playwright/test'

const WRONG = 'class Solution:\n    def two_price_tags(self, prices, gift):\n        return [7, 7]'

async function open(page: Page) {
  await page.getByRole('navigation', { name: 'Main' }).getByRole('button', { name: 'Questions', exact: true }).click()
  await page.getByRole('searchbox', { name: 'Search questions' }).fill('Two Price Tags')
  await page.locator('.problems button').first().click()
  await expect(page.getByRole('textbox', { name: /^Your Python code/ })).toBeVisible()
}

test('code is kept, and a mistake nobody could name can be named on the spot', async ({ page }) => {
  await page.goto('./')
  await expect(page.getByRole('navigation', { name: 'Main' })).toBeVisible({ timeout: 60_000 })
  await expect(page.locator('.logo img'), 'the logo loads').not.toHaveJSProperty('naturalWidth', 0)
  await open(page)
  const editor = page.getByRole('textbox', { name: /^Your Python code/ })
  await editor.fill(WRONG)
  await page.getByRole('button', { name: 'Run all tests' }).click()
  await expect(page.getByRole('heading', { name: 'Wrong answer' })).toBeVisible({ timeout: 20_000 })

  const ask = page.getByLabel('What went wrong?')
  await expect(ask.getByRole('option', { name: 'Wrong join' })).toHaveCount(0)
  await ask.selectOption({ label: 'Misread the problem' })
  await expect(page.getByText('Kind of mistake: Misread the problem. You have made it once.')).toBeVisible()

  await page.getByRole('button', { name: 'Leave this problem' }).click()
  await page.reload()
  await open(page)
  await expect(editor).toContainText('return [7, 7]')
})
