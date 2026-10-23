Add-Type @"
using System;
using System.Runtime.InteropServices;
using System.Text;
using System.Diagnostics;
using System.Collections.Generic;

public class WindowFinder {
    [DllImport("user32.dll")] 
    public static extern bool EnumWindows(EnumWindowsProc lpEnumFunc, IntPtr lParam);
    [DllImport("user32.dll")] 
    public static extern bool IsWindowVisible(IntPtr hWnd);
    [DllImport("user32.dll", CharSet = CharSet.Unicode)] 
    public static extern int GetWindowText(IntPtr hWnd, StringBuilder lpString, int nMaxCount);
    [DllImport("user32.dll", CharSet = CharSet.Unicode)] 
    public static extern int GetClassName(IntPtr hWnd, StringBuilder lpClassName, int nMaxCount);
    [DllImport("user32.dll")] 
    public static extern bool GetWindowRect(IntPtr hWnd, out RECT lpRect);
    [DllImport("user32.dll")] 
    public static extern int GetWindowLong(IntPtr hWnd, int nIndex);
    [DllImport("user32.dll")] 
    public static extern uint GetWindowThreadProcessId(IntPtr hWnd, out uint lpdwProcessId);
    
    public delegate bool EnumWindowsProc(IntPtr hWnd, IntPtr lParam);
    
    [StructLayout(LayoutKind.Sequential)]
    public struct RECT { public int Left, Top, Right, Bottom; }
    
    public static List<string> Find() {
        var results = new List<string>();
        EnumWindows(delegate(IntPtr hWnd, IntPtr lParam) {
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
                
                if (w > 30 && h > 10) {
                    string procName = "?";
                    try { procName = Process.GetProcessById((int)pid).ProcessName; } catch {}
                    
                    string flags = "";
                    if ((exStyle & 0x8) != 0) flags += "TOPMOST ";
                    if ((exStyle & 0x80000) != 0) flags += "LAYERED ";
                    if ((exStyle & 0x80) != 0) flags += "TOOLWIN ";
                    if ((exStyle & 0x20) != 0) flags += "TRANSPARENT ";
                    if (flags == "") flags = "-";
                    
                    results.Add(String.Format("{0}x{1} @ ({2},{3}) | {4} | {5} | {6} | {7}", 
                        w, h, rect.Left, rect.Top, flags.Trim(), procName, cls, title));
                }
            }
            return true;
        }, IntPtr.Zero);
        return results;
    }
}
"@

$windows = [WindowFinder]::Find()
Write-Host "=== ALL VISIBLE WINDOWS ($($windows.Count)) ==="
foreach ($w in $windows) { Write-Host $w }
