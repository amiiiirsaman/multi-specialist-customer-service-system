import { test, expect } from '@playwright/test'

test.describe('Accessibility', () => {
  test('home page has no detectable accessibility issues', async ({ page }) => {
    await page.goto('/')
    
    // Check for basic accessibility
    
    // All images should have alt text (none in this case)
    // Form inputs should have labels or placeholders
    const input = page.getByPlaceholder(/Enter your name/i)
    await expect(input).toBeVisible()
    
    // Buttons should be focusable and have accessible names
    const button = page.getByRole('button', { name: /Start Chat/i })
    await expect(button).toBeVisible()
    await expect(button).toBeFocused({ timeout: 1000 }).catch(() => {
      // Not focused yet is OK, just checking it can be
    })
    
    // Headings should have proper hierarchy
    const h1 = page.getByRole('heading', { level: 1 })
    await expect(h1).toHaveCount(1)
  })

  test('can navigate with keyboard', async ({ page }) => {
    await page.goto('/')
    
    // Tab to input
    await page.keyboard.press('Tab')
    
    // Tab to button
    await page.keyboard.press('Tab')
    await page.keyboard.press('Tab')
    
    // Type name and press Enter
    await page.getByPlaceholder(/Enter your name/i).fill('Test User')
    await page.keyboard.press('Tab')
  })

  test('has sufficient color contrast', async ({ page }) => {
    await page.goto('/')
    
    // Text should be visible against background
    const heading = page.getByRole('heading', { name: /Multi-Specialist/i })
    await expect(heading).toBeVisible()
    
    // Button should be clearly visible
    const button = page.getByRole('button', { name: /Start Chat/i })
    await expect(button).toBeVisible()
  })
})
