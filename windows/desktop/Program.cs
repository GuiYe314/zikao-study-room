using System.Diagnostics;
using System.Reflection;
using System.Text.Json;
using Microsoft.Web.WebView2.Core;
using Microsoft.Web.WebView2.WinForms;
using Velopack;

internal static class Program
{
#if DESKTOP_TEST
    internal const string Profile = "ZikaoStudyRoomTest";
    internal static readonly string Data = Path.Combine(Path.GetTempPath(), Profile);
#else
    internal const string Profile = "ZikaoStudyRoomDesktop";
    internal static readonly string Data = Path.Combine(
        Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
        "GuiYe314", Profile);
#endif

    [STAThread]
    static void Main()
    {
        // Velopack also invokes this entry point for install/update lifecycle events.
        using var guard = new Mutex(true, @"Local\GuiYe314." + Profile, out bool first);
        VelopackApp.Build().SetAutoApplyOnStartup(first).Run();
        if (!first) return;
        ApplicationConfiguration.Initialize();
        Application.Run(new StudyWindow());
    }
}

internal sealed class StudyWindow : Form
{
    const string Host = "studyroom.example";
    const string StartUrl = "https://" + Host + "/index.html";
    readonly WebView2 view = new() { Dock = DockStyle.Fill };
    readonly string content = Path.Combine(AppContext.BaseDirectory, "www");
    readonly CancellationTokenSource stopping = new();
    readonly string version = Assembly.GetExecutingAssembly().GetName().Version!.ToString(3);
    string state = "正在检查软件和学习资料…";
    bool started;

    internal StudyWindow()
    {
        Text = "自考练习室   ·   " + version;
        Icon = Icon.ExtractAssociatedIcon(Application.ExecutablePath);
        StartPosition = FormStartPosition.CenterScreen;
        MinimumSize = new Size(420, 480);
        Size = new Size(1270, 850);
        Controls.Add(view);
#if DESKTOP_TEST
        ShowInTaskbar = false;
        WindowState = FormWindowState.Minimized;
#endif
        Shown += Open;
        FormClosing += (_, _) => stopping.Cancel();
    }

    async void Open(object? sender, EventArgs args)
    {
        try
        {
            Directory.CreateDirectory(Program.Data);
            var env = await CoreWebView2Environment.CreateAsync(null, Path.Combine(Program.Data, "WebView2"));
            await view.EnsureCoreWebView2Async(env);
            var core = view.CoreWebView2;
            core.SetVirtualHostNameToFolderMapping(Host, content, CoreWebView2HostResourceAccessKind.Deny);
            core.Settings.AreHostObjectsAllowed = false;
            core.NavigationStarting += (_, e) => {
                if (e.Uri.Split('#')[0] == StartUrl || e.Uri.StartsWith("blob:https://" + Host + "/")) return;
                e.Cancel = true;
                if (e.IsUserInitiated) OpenLink(e.Uri);
            };
            core.NewWindowRequested += (_, e) => {
                e.Handled = true;
                if (e.IsUserInitiated) OpenLink(e.Uri);
            };
            core.WebMessageReceived += async (_, e) => {
                if (e.Source.Split('#')[0] != StartUrl || e.WebMessageAsJson != "\"ready\"") return;
                await ShowState(state);
                if (started) return;
                started = true;
#if DESKTOP_TEST
                await DesktopProbe.Run(view, version);
#endif
                await UpdateLoop(stopping.Token);
            };
            core.Navigate(StartUrl);
        }
        catch (Exception ex)
        {
            if (stopping.IsCancellationRequested) return;
            MessageBox.Show(this, "请检查 Microsoft Edge WebView2 运行时和安装目录。\n" + ex.Message, Text);
            Close();
        }
    }

    void OpenLink(string link)
    {
        if (!Uri.TryCreate(link, UriKind.Absolute, out var uri) ||
            uri.Scheme is not ("https" or "http")) return;
        string target = uri.AbsoluteUri;
        if (uri.Host == Host)
        {
            var name = Uri.UnescapeDataString(uri.AbsolutePath.TrimStart('/'));
            if (name != Path.GetFileName(name) || !new[] {".html",".pdf",".ics",".md"}.Contains(Path.GetExtension(name))) return;
            target = Path.Combine(content, name);
            if (!File.Exists(target)) return;
        }
        try { Process.Start(new ProcessStartInfo(target) { UseShellExecute = true }); }
        catch (Exception) { MessageBox.Show(this, "无法打开链接，请检查默认浏览器或文件关联。", Text); }
    }

    async Task ShowState(string text)
    {
        state = text;
#if DESKTOP_TEST
        File.AppendAllText(Path.Combine(Program.Data, "probe.txt"), version + " " + text + Environment.NewLine);
#endif
        if (stopping.IsCancellationRequested) return;
        try { await view.ExecuteScriptAsync($"window.setDesktopStatus?.({JsonSerializer.Serialize(text)})"); }
        catch (InvalidOperationException) { /* window already closed */ }
    }

    async Task UpdateLoop(CancellationToken token)
    {
        try
        {
            while (!token.IsCancellationRequested)
            {
                try
                {
                    var text = await Task.Run(() => CheckForUpdate(token), token);
                    await ShowState(text);
#if DESKTOP_TEST
                    await Task.Delay(5000,token);
                    Close();
                    return;
#endif
                }
                catch (Exception) when (token.IsCancellationRequested) { return; }
                catch (Exception) when (!token.IsCancellationRequested)
                {
                    await ShowState("暂时无法检查或下载更新。当前版本仍可用，下次启动时重试。");
                }
                await Task.Delay(TimeSpan.FromHours(4), token);
            }
        }
        catch (OperationCanceledException) when (token.IsCancellationRequested) { }
    }

    static async Task<string> CheckForUpdate(CancellationToken token)
    {
#if DESKTOP_TEST
        var manager = new UpdateManager(Path.Combine(Program.Data, "feed"));
#else
        var manager = new UpdateManager("https://github.com/GuiYe314/zikao-study-room/releases/latest/download/");
#endif
        if (!manager.IsInstalled) return "开发预览版。请使用安装包启用自动更新。";
        if (manager.UpdatePendingRestart == null)
        {
            var next = await manager.CheckForUpdatesAsync();
            if (next == null) return "软件和学习资料已是最新版。";
            token.ThrowIfCancellationRequested();
            await manager.DownloadUpdatesAsync(next, null, token);
        }
        return "新版已准备好。可继续答题，下次打开时自动更新。";
    }
}
