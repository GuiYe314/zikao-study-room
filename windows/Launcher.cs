using System;
using System.Diagnostics;
using System.IO;
using System.IO.Compression;
using System.Reflection;
using System.Windows.Forms;

[assembly: AssemblyTitle("自考练习室")]
[assembly: AssemblyProduct("自考练习室")]

internal static class Launcher
{
    [STAThread]
    private static int Main()
    {
        try
        {
            // Shift keeps the offline copy and its existing file:// data accessible.
            if ((Control.ModifierKeys & Keys.Shift) == 0)
            {
                Process.Start(new ProcessStartInfo("https://guiye314.github.io/zikao-study-room/") {
                    UseShellExecute = true
                });
                return 0;
            }
            string folder = Path.Combine(Environment.GetFolderPath(
                Environment.SpecialFolder.LocalApplicationData), "ZikaoStudyRoom");
            Directory.CreateDirectory(folder);
            using (var stream = Assembly.GetExecutingAssembly().GetManifestResourceStream("room.zip"))
            using (var archive = new ZipArchive(stream, ZipArchiveMode.Read))
            {
                foreach (var entry in archive.Entries)
                {
                    if (entry.FullName != Path.GetFileName(entry.FullName))
                        throw new InvalidDataException("资源路径无效。");
                    string target = Path.Combine(folder, entry.FullName);
                    string temp = Path.Combine(folder, Path.GetRandomFileName());
                    try
                    {
                        using (var input = entry.Open())
                        using (var output = new FileStream(temp, FileMode.CreateNew, FileAccess.Write))
                            input.CopyTo(output);
                        if (File.Exists(target)) File.Replace(temp, target, null);
                        else File.Move(temp, target);
                    }
                    finally { File.Delete(temp); }
                }
            }
            Process.Start(new ProcessStartInfo(Path.Combine(folder, "index.html")) {
                UseShellExecute = true
            });
            return 0;
        }
        catch (Exception ex)
        {
            MessageBox.Show("打开失败。请检查磁盘空间和默认浏览器设置。\n" + ex.Message,
                "自考练习室", MessageBoxButtons.OK, MessageBoxIcon.Error);
            return 1;
        }
    }
}
