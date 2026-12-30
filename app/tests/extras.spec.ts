import { expect, test } from '@playwright/test'

test('the rescue plan stays, a wrong code is refused, and the hydra opens', async ({ page }) => {
  await page.goto('./')
  const menu = page.getByRole('navigation', { name: 'Main' }), open = (name: string) => menu.getByRole('button', { name, exact: true }).click()
  await expect(menu).toBeVisible({ timeout: 60_000 })

  await open('Today')
  await page.getByLabel('Time left').selectOption({ label: '1 hour' })
  await page.getByRole('button', { name: 'Make a rescue plan' }).click()
  const plan = page.getByRole('region', { name: 'Rescue plan' })
  await expect(plan.getByText('Stop learning')).toBeVisible()
  await plan.getByRole('checkbox').first().check()
  await open('Interview')
  await page.getByRole('button', { name: 'With a friend' }).click()
  await page.getByLabel('Code of your friend').fill('ABCDE-FGHJK-MNPQR')
  await page.getByRole('button', { name: 'Accept the challenge' }).click()
  await expect(page.getByText('This code is not right. Check it sign by sign.')).toBeVisible()

  await open('Today')
  await expect(plan.getByRole('checkbox').first()).toBeChecked()
  await plan.getByRole('button', { name: 'Put this plan away' }).click()
  await expect(plan).toHaveCount(0)

  await open('Train')
  await page.getByRole('button', { name: /^The mistake hydra/ }).click()
  await expect(page.getByRole('heading', { name: 'The mistake hydra' })).toBeVisible()
  await expect(page.getByText('It has 5 heads.')).toBeVisible()
})
