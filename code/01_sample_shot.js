// 01-3 에서 보여 주는 '비교용 예시 페이지'를 브라우저로 열어 화면을 캡처합니다.
// 이 파일은 클로드가 만든 결과가 아니라, 이 책이 비교용으로 직접 준비한 예시입니다.
// 사용법: node 01_sample_shot.js  → ../assets/p01-3-sample.png  (Playwright 필요, CI 에서는 실행하지 않음)
const { chromium } = require('playwright');
const path = require('path');
const { pathToFileURL } = require('url');

(async () => {
  const src = pathToFileURL(path.join(__dirname, 'sample_first', 'index.html')).href;
  const out = path.join(__dirname, '..', 'assets', 'p01-3-sample.png');
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 720, height: 420 }, deviceScaleFactor: 2 });
  await page.goto(src);
  console.log('제목:', await page.title());
  console.log('h1:', await page.innerText('h1'));
  console.log('목록 항목 수:', await page.locator('li').count());
  await page.screenshot({ path: out });
  await browser.close();
  console.log('저장:', path.basename(out));
})();
