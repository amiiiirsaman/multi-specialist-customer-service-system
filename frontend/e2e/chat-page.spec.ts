import { test, expect } from '@playwright/test'

test.describe('Chat Page', () => {
  test.beforeEach(async ({ page }) => {
    // Mock session start API
    await page.route('**/api/v1/sessions/start', async route => {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          session_id: 'test_session_123',
          token: 'test_token',
          expires_in: 3600,
          websocket_url: 'ws://localhost:8000/ws/test_session_123',
        }),
      })
    })

    // Start a session first
    await page.goto('/')
    await page.getByPlaceholder(/Enter your name/i).fill('Test User')
    await page.getByRole('button', { name: /Start Chat/i }).click()
    
    // Wait for navigation to chat page
    await page.waitForURL(/\/chat\//)
  })

  test('displays chat header', async ({ page }) => {
    await expect(page.getByText('Customer Support')).toBeVisible()
  })

  test('displays connection status', async ({ page }) => {
    await expect(page.getByText(/Connected|Connecting/i)).toBeVisible()
  })

  test('displays welcome message', async ({ page }) => {
    await expect(page.getByText(/Welcome to Customer Support/i)).toBeVisible()
  })

  test('has message input', async ({ page }) => {
    await expect(page.getByPlaceholder(/Type your message/i)).toBeVisible()
  })

  test('can type in message input', async ({ page }) => {
    const input = page.getByPlaceholder(/Type your message/i)
    await input.fill('Hello, I need help')
    await expect(input).toHaveValue('Hello, I need help')
  })

  test('shows help text for keyboard shortcuts', async ({ page }) => {
    await expect(page.getByText(/Press Enter to send/i)).toBeVisible()
  })

  test('has back button', async ({ page }) => {
    // Find button that navigates back
    const backButton = page.locator('button').first()
    await expect(backButton).toBeVisible()
  })

  test('can navigate back to home', async ({ page }) => {
    const backButton = page.locator('button').first()
    await backButton.click()
    
    await expect(page).toHaveURL('/')
  })
})
