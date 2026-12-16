#if DESKTOP_TEST
using Microsoft.Web.WebView2.WinForms;

internal static class DesktopProbe
{
    internal static async Task Run(WebView2 view, string version)
    {
        var path = Path.Combine(Program.Data, "probe.txt");
        var before = await view.ExecuteScriptAsync(
            "[buildInfo.version,base.length,sumQ(base),!!userSQL,db.notebook?.book_13013_0,db.runs[0]?.a?.[0],db.runs[0]?.end||null]");
        File.AppendAllText(path, version+" "+before+Environment.NewLine);
        if (version == "1.5.9")
            await view.ExecuteScriptAsync(
                "readUnit('13013',0);writeNote('upgrade-probe');start('unit13013','学习');choose(2);");
    }
}
#endif
