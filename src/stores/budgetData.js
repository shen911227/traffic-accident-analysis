async function fetchJSON(url) {
  const response = await fetch(url)
  const text = await response.text()

  console.log('預算資料讀取：', {
    url: response.url,
    status: response.status,
    contentType: response.headers.get('content-type'),
    preview: text.substring(0, 150)
  })

  if (!response.ok) {
    throw new Error(`HTTP ${response.status}：${url}`)
  }

  return JSON.parse(text)
}

export async function loadBudgetData() {
  return fetchJSON('/budget114.json')
}