import { chromium } from 'playwright'
import { mkdir } from 'node:fs/promises'
import path from 'node:path'

const baseURL = process.env.BASE_URL ?? 'http://127.0.0.1:5173'
const projectDir = process.env.PROJECT_DIR
const outputDir = path.resolve('test-results')
await mkdir(outputDir, { recursive: true })

const browser = await chromium.launch({ headless: true })
const page = await browser.newPage({ viewport: { width: 1536, height: 1024 } })
const consoleErrors = []
page.on('console', (message) => {
  if (message.type() === 'error') consoleErrors.push(message.text())
})

try {
  await page.goto(baseURL, { waitUntil: 'networkidle' })
  await page.getByRole('heading', { name: '프로젝트 구조를 한눈에' }).waitFor()
  await page.screenshot({ path: path.join(outputDir, 'empty-desktop.png'), fullPage: true })

  if (projectDir) {
    await page.locator('input[type="file"]').setInputFiles(projectDir)
    await page.locator('.graph-node').first().waitFor({ timeout: 20_000 })
    await page.getByText('분석 완료').waitFor()
    await page.locator('.file-row').nth(1).click()
    await page.locator('.search-control input').fill('analyzer')
    await page.getByRole('button', { name: /맞춤/ }).click()
    await page.screenshot({ path: path.join(outputDir, 'analysis-desktop.png'), fullPage: true })
  }

  await page.setViewportSize({ width: 390, height: 844 })
  await page.screenshot({ path: path.join(outputDir, 'analysis-mobile.png'), fullPage: true })
  if (consoleErrors.length) throw new Error(`Browser console errors:\n${consoleErrors.join('\n')}`)
  console.log('Smoke test passed')
} finally {
  await browser.close()
}
