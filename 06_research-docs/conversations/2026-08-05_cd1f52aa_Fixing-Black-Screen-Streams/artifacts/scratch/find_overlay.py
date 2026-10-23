import ctypes
import ctypes.wintypes as wt

user32 = ctypes.windll.user32

WNDENUMPROC = ctypes.WINFUNCTYPE(ctypes.c_bool, wt.HWND, wt.LPARAM)
results = []

def enum_handler(hwnd, lParam):
    if user32.IsWindowVisible(hwnd):
        title = ctypes.create_unicode_buffer(256)
        user32.GetWindowTextW(hwnd, title, 256)
        classname = ctypes.create_unicode_buffer(256)
        user32.GetClassNameW(hwnd, classname, 256)
        rect = wt.RECT()
        user32.GetWindowRect(hwnd, ctypes.byref(rect))
        w = rect.right - rect.left
        h = rect.bottom - rect.top
        exstyle = user32.GetWindowLongW(hwnd, -20)
        
        if w > 50 and h > 20:
            layered = bool(exstyle & 0x00080000)
            topmost = bool(exstyle & 0x00000008)
            toolwin = bool(exstyle & 0x00000080)
            results.append({
                'title': title.value or '(no title)',
                'class': classname.value,
                'w': w, 'h': h,
                'x': rect.left, 'y': rect.top,
                'layered': layered,
                'topmost': topmost,
                'toolwin': toolwin,
                'hwnd': hex(hwnd)
            })
    return True

user32.EnumWindows(WNDENUMPROC(enum_handler), 0)

print(f"Found {len(results)} visible windows:\n")
for r in sorted(results, key=lambda x: (-x['topmost'], -x['layered'])):
    flags = []
    if r['topmost']: flags.append('TOPMOST')
    if r['layered']: flags.append('LAYERED')
    if r['toolwin']: flags.append('TOOLWIN')
    flag_str = ','.join(flags) if flags else '-'
    print(f"[{flag_str:>20}] {r['w']:>5}x{r['h']:<5} @ ({r['x']:>5},{r['y']:>5})  {r['class'][:25]:<25}  {r['title'][:60]}")
