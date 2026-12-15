// Run only on request. Git handles authentication outside the browser.
const { execFileSync } = require('node:child_process')
const fs = require('node:fs')
const readline = require('node:readline/promises')
const local = require('./version.json')
const repo = 'GuiYe314/zikao-study-room'
const url = 'https://github.com/' + repo
const stable = /^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$/
function compare(a,b) {
  const y=b.split('.').map(Number)
  return a.split('.').map((x,i)=>Number(x)-y[i]).find(n=>n!==0)||0
}
function git(...args) {
  return execFileSync('git',['-c','credential.username=GuiYe314',...args],
    {cwd:__dirname,encoding:'utf8',timeout:120000,stdio:['ignore','pipe','pipe']}).trim()
}
function clean() {
  if (git('branch','--show-current')!=='main' || git('status','--porcelain')) {
    throw Error('仅可更新工作区干净的 main 分支。请先保存本地修改。')
  }
}
async function main() {
  console.log('自考练习室   本地版本 v'+local.version)
  if (!fs.existsSync(__dirname+'/.git')) {
    console.log('此目录为下载版。请在网页的“更新”中备份并下载新版 ZIP。\n'+url+'/releases/latest')
    return
  }
  if (local.project!==repo || !stable.test(local.version) ||
      ![url,url+'.git','git@github.com:'+repo+'.git'].includes(git('remote','get-url','origin'))) {
    throw Error('版本信息或仓库地址不匹配，已停止。')
  }
  const tags=git('ls-remote','--refs','--tags','origin','refs/tags/v*').split('\n')
    .map(line=>line.trim().split('refs/tags/v')[1]).filter(v=>v&&stable.test(v)).sort(compare)
  if (!tags.length) throw Error('没有可用的稳定版本。')
  const latest=tags.at(-1)
  console.log('GitHub 稳定版本 v'+latest)
  if(compare(latest,local.version)<=0) {console.log('无需更新。'); return}
  console.log('发现新版，更新说明见 '+url+'/releases/tag/v'+latest)
  if(process.argv.includes('--check')) return
  clean()
  const head=git('rev-parse','HEAD')
  const rl=readline.createInterface({input:process.stdin,output:process.stdout})
  let answer
  try{answer=await rl.question('请先在网页备份数据、结束考试并关闭页面。输入 Y 更新，回车取消。 ')}
  finally{rl.close()}
  if(answer.trim().toUpperCase()!=='Y') {console.log('已取消。');return}
  git('fetch','--no-tags','origin','refs/tags/v'+latest)
  const commit=git('rev-parse','FETCH_HEAD^{commit}')
  const remote=JSON.parse(git('show',commit+':version.json'))
  if(remote.project!==repo || remote.version!==latest) throw Error('版本号与文件不符，已停止。')
  clean()
  if(git('rev-parse','HEAD')!==head || git('merge-base',head,commit)!==head) {
    throw Error('本地提交与发布版本存在分歧，已停止。')
  }
  git('merge','--ff-only',commit)
  console.log('已更新至 v'+latest+'。请重新打开 index.html。')
}
main().catch(e=>{
  console.error(e.code==='ENOENT'?'未找到 Git，请安装 Git 或下载 ZIP。':
    e.cmd?'Git 操作未完成，请检查网络、仓库权限及本地修改。':e.message)
  process.exitCode=1
})
