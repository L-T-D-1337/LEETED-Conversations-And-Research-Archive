import subprocess
import json

# Use PowerShell to get ALL windows with their details
ps_script = '''
Add-Type @"
using System;
using System.Runtime.InteropServices;
using System.Text;
using System.Collections.Generic;

public class WinEnum {
    [DllImport("user32.dll")] public static extern bool EnumWindows(EnumWindowsProc lpEnumFunc, IntPtr lParam);
    [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr hWnd);
    [DllImport("user32.dll")] public static extern int GetWindowText(IntPtr hWnd, StringBuilder lpString, int nMaxCount);
    [DllImport("user32.dll")] public static extern int GetClassName(IntPtr hWnd, StringBuilder lpClassName, int nMaxCount);
    [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr hWnd, out RECT lpRect);
    [DllImport("user32.dll")] public static extern int GetWindowLong(IntPtr hWnd, int nIndex);
    [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr hWnd, out uint lpdwProcessId);
    
    public delegate bool EnumWindowsProc(IntPtr hWnd, IntPtr lParam);
    
    [StructLayout(LayoutKind.Sequential)]
    public struct RECT { public int Left, Top, Right, Bottom; }
    
    public static List<string> GetAllWindows() {
        var results = new List<string>();
        EnumWindows((hWnd, lParam) => {
            if (IsWindowVisible(hWnd)) {
                var title = new StringBuilder(256);
                GetWindowText(hWnd, title, 256);
                var cls = new StringBuilder(256);
                GetClassName(hWnd, cls, 256);
                RECT rect;
                GetWindowRect(hWnd, out rect);
                int w = rect.Right - rect.Left;
                int h = rect.Bottom - rect.Top;
                int exStyle = GetWindowLong(hWnd, -20);
                uint pid;
                GetWindowThreadProcessId(hWnd, out pid);
                bool topmost = (exStyle & 0x8) != 0;
                bool layered = (exStyle & 0x80000) != 0;
                bool toolwin = (exStyle & 0x80) != 0;
                bool transparent = (exStyle & 0x20) != 0;
                if (w > 30 && h > 10) {
                    string procName = "";
                    try { procName = System.Diagnostics.Process.GetProcessById((int)pid).ProcessName; } catch {}
                    string flags = "";
                    if (topmost) flags += "TOP ";
                    if (layered) flags += "LAY ";
                    if (toolwin) flags += "TOOL ";
                    if (transparent) flags += "TRANS ";
                    results.Add(string.Format("[{0,-20}] {1,5}x{2,-5} ({3,5},{4,5}) PID:{5,-6} Proc:{6,-25} Class:{7,-30} Title:{8}", 
                        flags.Trim(), w, h, rect.Left, rect.Top, pid, procName, cls.ToString().Substring(0, Math.Min(30, cls.Length)), title));
                }
            }
            return true;
        }, IntPtr.Zero);
        return results;
    }
}
"@

$windows = [WinEnum]::GetAllWindows()
foreach ($w in $windows) { Write-Output $w }
'''

result = subprocess.run(['powershell', '-NoProfile', '-Command', ps_script], capture_output=True, text=True, timeout=15)
print(result.stdout)
if result.stderr:
    # Filter out noise
    for line in result.stderr.split('\n'):
        if line.strip() and 'Atuin' not in line and 'profile.ps1' not in line and 'CategoryInfo' not in line and 'FullyQualifiedErrorId' not in line and 'Zeichen' not in line and '~~~' not in line:
            print("ERR:", line)
