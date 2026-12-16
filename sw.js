// Run python windows/web_assets.py after changing a course or the app.
const prefix = 'zikao-study-room-'
// manifest
const bundle = prefix + 'a05351577c9c4c2cb2393d48'
const files = {
  "index.html": "sha256-HrMyr58D4JjmRkDwWdpf7aMeu9KzmA+sddxpvkE+0sM=",
  "陕西升学资料/13013高级语言程序设计-16周学习卡.html": "sha256-ES106vfaF/qrTbaGUl4lmZDOzEIiR3SnD4PzGtEmOpk=",
  "陕西升学资料/13013高级语言程序设计-历年试题.html": "sha256-YSoS0hwxfqfgElh5GEMaJpYg8ejCTGYq1w8wGfjeh54=",
  "陕西升学资料/2027西电硕士专业目录.pdf": "sha256-YOP3OEwCrPbDmgvgn2Ki+F95csBc07NmaErY7pmiHsE=",
  "陕西升学资料/2027西电硕士招生简章.pdf": "sha256-+x0m6Imz0Kam6ud+9+fNwkKcQ4MP5HkzbItMI25++QI=",
  "陕西升学资料/2027西邮836数字电路逻辑设计大纲.pdf": "sha256-vU+xT+ni/ugLP3Y/OWrTfKRGQkizeBDPzMsNix+niWI=",
  "陕西升学资料/2027西邮硕士专业目录.pdf": "sha256-B8t2VpCNjv3oMV9qbQ7f7uNNxS87NyGdm4pFTVxpT7A=",
  "陕西升学资料/2027西邮硕士参考书目.pdf": "sha256-1+vlmCJjFDEF6x92LFIHprnFC4JHxr4bQvw/YuLDLrE=",
  "陕西升学资料/2027陕西自考课程安排.pdf": "sha256-USiASco6zV5p/uszU5XjLIyjUx5QMWp0rs/PZTSuJpk=",
  "陕西升学资料/sql-wasm-inline.js": "sha256-suTQQHj791Dh2NS1sabo5wSqdwuI/yqaQkg4ukrpUlk=",
  "陕西升学资料/sql.js-LICENSE.txt": "sha256-YKP25Neym0MhNZ5oOzbPGY0k9Y4kWCBw9W5vqJ1e4r4=",
  "陕西升学资料/textbooks.js": "sha256-P5EEG0eUFa07vVG0ALqFZ328wmRNFuZcJOuufZOwaSM=",
  "陕西升学资料/在职备用路线-12周行动清单.md": "sha256-rmY5ZI0uccK3zHAfc5XVs07Etw0z9/e5lF3rMtSsKcg=",
  "陕西升学资料/在职学历提升计划-080901.md": "sha256-3N/JTgoh/m25/WSkBYsqYxZzQ87d9bAfXA9lOpCkTpQ=",
  "陕西升学资料/数字芯片前端设计学习计划.md": "sha256-QBUdLcDf/s/tjrM8bdfSUyfKeOfSx1gLEL6dUmjGw/4=",
  "陕西升学资料/硬件主线学习计划.html": "sha256-j//4evqsS9wOu1ZZIPUDkIu61KwrY21YcLk4pxcpW8k=",
  "陕西升学资料/西安FPGA与数字IC招聘样本-20261215.md": "sha256-ph/oKPFn+YzCjSbEHpc8Jz9cbqZDEYDPA94outrl9Yg=",
  "陕西升学资料/西电2021年学士学位规定-历史参考.pdf": "sha256-8Mau1fvnk/hPYTlT++TMVeR34DH1PzzaMymk1xszBy4=",
  "陕西升学资料/西电自考080901与计算机架构AI芯片规划.md": "sha256-wm2OILpPjrdIOvSHHvgHbSQeyFfRUEK8mCuWz258jXc=",
  "陕西升学资料/陕西自考080901-2027考程与提醒.ics": "sha256-GKbmzcWuUrBLu0CiCZGDIvKWXmxgRmiTkQTw0PxHGcY="
}
// end
const root = self.registration.scope
const pages = new Set(Object.keys(files).map(path => new URL(path, root).href))
self.addEventListener('install', event => event.waitUntil((async () => {
  const cache = await caches.open(bundle)
  // addAll commits only when every response is successful and verified.
  await cache.addAll(Object.entries(files).map(([path, integrity]) =>
    new Request(new URL(path, root), {cache:'reload', integrity})))
  await self.skipWaiting()
})()))
self.addEventListener('activate', event => event.waitUntil((async () => {
  await self.clients.claim()
  for (const name of await caches.keys()) {
    if (name.startsWith(prefix) && name !== bundle) await caches.delete(name)
  }
})()))
self.addEventListener('fetch', event => {
  const req = event.request
  if (req.method !== 'GET') return
  const url = new URL(req.url)
  url.search = ''
  if (url.href === root) url.pathname += 'index.html'
  if (!pages.has(url.href)) return
  event.respondWith(caches.open(bundle).then(cache => cache.match(url.href)).then(hit => hit || fetch(req)))
})
