import { test, expect } from '@playwright/test'

test.describe('Responsive Design', () => {
  test('home page is responsive on mobile', async ({ page }) => {
    await page.setViewportSize({ width: 375, height: 667 })
    await page.goto('/')
    
    // Main elements should be visible on mobile
    await expect(page.getByRole('heading', { name: /Multi-Specialist/i })).toBeVisible()
    await expect(page.getByPlaceholder(/Enter your name/i)).toBeVisible()
    await expect(page.getByRole('button', { name: /Start Chat/i })).toBeVisible()
  })

  test('home page is responsive on tablet', async ({ page }) => {
    await page.setViewportSize({ width: 768, height: 1024 })
    await page.goto('/')
    
    await expect(page.getByRole('heading', { name: /Multi-Specialist/i })).toBeVisible()
    await expect(page.getByPlaceholder(/Enter your name/i)).toBeVisible()
  })

  test('home page is responsive on desktop', async ({ page }) => {
    await page.setViewportSize({ width: 1920, height: 1080 })
    await page.goto('/')
    
    await expect(page.getByRole('heading', { name: /Multi-Specialist/i })).toBeVisible()
    
    // Agent cards should be in a row on desktop
    await expect(page.getByText('Router Agent')).toBeVisible()
    await expect(page.getByText('Account Specialist')).toBeVisible()
  })
})
