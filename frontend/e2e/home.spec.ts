import { test, expect } from '@playwright/test'

test.describe('Home Page', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/')
  })

  test('has title', async ({ page }) => {
    await expect(page).toHaveTitle(/Customer Service/i)
  })

  test('displays welcome heading', async ({ page }) => {
    await expect(page.getByRole('heading', { name: /Multi-Specialist AI Support/i })).toBeVisible()
  })

  test('has name input field', async ({ page }) => {
    await expect(page.getByPlaceholder(/Enter your name/i)).toBeVisible()
  })

  test('has start chat button', async ({ page }) => {
    await expect(page.getByRole('button', { name: /Start Chat/i })).toBeVisible()
  })

  test('displays agent cards', async ({ page }) => {
    await expect(page.getByText('Router Agent')).toBeVisible()
    await expect(page.getByText('Account Specialist')).toBeVisible()
    await expect(page.getByText('Fraud Prevention')).toBeVisible()
    await expect(page.getByText('Investment Advisor')).toBeVisible()
  })

  test('shows error when starting chat without name', async ({ page }) => {
    page.on('dialog', async dialog => {
      expect(dialog.message()).toContain('Please enter your name')
      await dialog.accept()
    })
    
    await page.getByRole('button', { name: /Start Chat/i }).click()
  })

  test('allows entering name', async ({ page }) => {
    const input = page.getByPlaceholder(/Enter your name/i)
    await input.fill('Test User')
    await expect(input).toHaveValue('Test User')
  })

  test('displays features section', async ({ page }) => {
    await expect(page.getByText('Instant Routing')).toBeVisible()
    await expect(page.getByText('Sentiment Aware')).toBeVisible()
    await expect(page.getByText('Quality Assured')).toBeVisible()
  })
})
