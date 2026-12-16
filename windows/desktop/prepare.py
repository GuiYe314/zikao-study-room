"""Prepare the WebView2 content folder without changing the Pages source."""

import argparse
from pathlib import Path
import shutil
import subprocess


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "陕西升学资料"
MAIN = SOURCE / "13013高级语言程序设计-历年试题.html"

UPDATE_CENTER = """
window.setDesktopStatus = function(text){
 window.desktopStatus = String(text || '等待桌面版更新状态…')
 const status = by('updateStatus')
 if(status) status.textContent = window.desktopStatus
}
function versionCenter(){
 dialog('桌面版更新',
  '<div class="versionBox">'+row('<h3>当前版本　v'+esc(buildInfo.version)+'</h3><small class="push">'+esc(buildInfo.date)+'</small>')+
  '<p id="updateStatus" class="muted" role="status" aria-live="polite"></p></div>'+
  '<h3>备份与迁移</h3>'+
  '<p>学习记录保存在本机，桌面版与网页版各自保存。恢复会替换桌面版现有记录，请先备份。</p>'+
  row(btn('下载 JSON 备份','backup()','solid')+btn('从备份恢复','closeD();manage()','soft'))+
  '<div class="versionBox"><h3>从网页版迁入</h3>'+
  '<p>用原来学习的浏览器打开网页版，点「备份」→「下载完整数据备份」。回到桌面版，点「从备份恢复」并选择下载的 JSON 文件。</p>'+
  '<a class="releaseLink" href="https://guiye314.github.io/zikao-study-room/" target="_blank" rel="noopener noreferrer">打开网页版导出备份 ↗</a></div>'+
  '<details><summary>本版内容</summary><ul>'+buildInfo.notes.map(s=>'<li>'+esc(s)+'</li>').join('')+'</ul></details>')
 window.setDesktopStatus(window.desktopStatus)
}

"""


def desktop_html(html):
    # Fail the build if the web page no longer has the expected boundaries.
    start = "const repoURL="
    end = "function info(){"
    init = "init().catch("
    if any(html.count(marker) != 1 for marker in (start, end, init)):
        raise ValueError("网页更新区或初始化代码已变更，请核对桌面版生成脚本。")
    before, web = html.split(start)
    _, after = web.split(end)
    html = before + UPDATE_CENTER + end + after
    html = html.replace(init, "init().then(()=>window.chrome?.webview?.postMessage('ready')).catch(")
    html = html.replace(
        "请保留本网页，内置试题由网页提供。更换浏览器或移动文件前请下载备份。",
        "桌面版与网页版的记录不会自动同步。换设备或恢复数据前请下载 JSON 备份。",
    )
    # Replace the web-only download controls' styles with desktop dialog styles.
    css_start = html.index("#updateStatus{")
    css_end = html.index("#dialog .tools{", css_start)
    return (html[:css_start] + "#updateStatus{overflow-wrap:anywhere}"
            "#dialog a.releaseLink{display:inline-block}" + html[css_end:])


def prepare(output):
    output = output.resolve()
    if output == ROOT or output == SOURCE or SOURCE in output.parents:
        raise ValueError("请为桌面版指定单独的输出目录。")
    tracked = subprocess.check_output(
        ["git", "ls-files", "-z", "--", SOURCE.name], cwd=ROOT
    ).decode("utf-8").split("\0")
    sources = [ROOT / name for name in tracked if name]
    if MAIN not in sources:
        raise ValueError("Git 未跟踪练习室主页面。")
    files = {}
    for source in sources:
        name = "index.html" if source == MAIN else source.name
        if name.casefold() in files:
            raise ValueError(f"桌面版文件名重复：{name}")
        files[name.casefold()] = (source, output / name)

    page = desktop_html(MAIN.read_text(encoding="utf-8"))
    output.mkdir(parents=True, exist_ok=True)
    for source, target in files.values():
        if source == MAIN:
            target.write_bytes(page.encode("utf-8"))
        else:
            shutil.copyfile(source, target)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, metavar="OUTPUTDIR")
    prepare(parser.parse_args().output)
