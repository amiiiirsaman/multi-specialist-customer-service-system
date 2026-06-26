import { test, expect } from '@playwright/test'

test.describe('Chat Flow', () => {
  test.beforeEach(async ({ page }) => {
    // Mock API response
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

    await page.goto('/')
  })

  test('can start a chat session', async ({ page }) => {
    await page.getByPlaceholder(/Enter your name/i).fill('Test User')
    await page.getByRole('button', { name: /Start Chat/i }).click()
    
    // Should navigate to chat page
    await expect(page).toHaveURL(/\/chat\/test_session_123/)
  })

  test('shows loading state when starting chat', async ({ page }) => {
    await page.getByPlaceholder(/Enter your name/i).fill('Test User')
    
    // Slow down the response to see loading state
    await page.route('**/api/v1/sessions/start', async route => {
      await new Promise(resolve => setTimeout(resolve, 500))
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
    
    await page.getByRole('button', { name: /Start Chat/i }).click()
    
    // Should show loading state
    await expect(page.getByText(/Starting.../i)).toBeVisible()
  })

  test('handles API error gracefully', async ({ page }) => {
    page.on('dialog', async dialog => {
      expect(dialog.message()).toContain('Failed to start')
      await dialog.accept()
    })

    await page.route('**/api/v1/sessions/start', async route => {
      await route.fulfill({
        status: 500,
        contentType: 'application/json',
        body: JSON.stringify({ error: 'Server error' }),
      })
    })
    
    await page.getByPlaceholder(/Enter your name/i).fill('Test User')
    await page.getByRole('button', { name: /Start Chat/i }).click()
  })
})
