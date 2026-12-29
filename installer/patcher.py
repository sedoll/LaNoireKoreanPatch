"""L.A. Noire Korean patch - installer / uninstaller (Python standard library only).

    patcher.py install [game folder]
    patcher.py uninstall [game folder]

How it works: Korean text is written into the Russian language slot of the game's string
tables, every UI font definition's Russian entry is pointed at two prebuilt Korean bitmap fonts
(they replace the unused Japanese fonts), Cyrillic UI artwork is swapped for
the English one (with Korean lettering put on the notebook pages) and settings.ini is switched to
Russian. Original game files are never modified, because the Rockstar
Games Launcher restores changed archives and refuses an exe with a broken signature: patched copies go
to <game>/update/final/pc and Ultimate ASI Loader (dinput8.dll) makes the game open those instead.
"""
import ctypes, glob, hashlib, json, os, re, shutil, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import atbstr, bigpc
from wad import wad_read, wad_write

DATA = os.path.join(ROOT, 'data')
BACKUP = os.path.join(ROOT, 'backup')
BIG_SOURCES = ['cases.big.pc'] + [f'dlc.dlc{i}.big.pc' for i in (1, 2, 3, 4, 5, 6, 8, 9)]
FULL_COPY = ['out.wad.pc', 'cases.big.pc']
ALL_FILES = ['out.wad.pc'] + BIG_SOURCES
LOADER = os.path.join(DATA, 'loader', 'dinput8.dll')
ROOT_ATB = 'out/attribute/root.atb.pc'
FONTS = ['japanese_font.fnt', 'japanese_font_0.dds', 'japanese_notebook_font.fnt', 'japanese_notebook_font_0.dds']
NOTEBOOK = 'out/ui/textures/notebook/russian/notebook_page_text.dds'
SLOT = 'ru'
TAG = re.compile(r'\[[^\]]*\]')
FONT_JA = re.compile(rb'\x08\x6e\x41\x97\x0a(..)(fonts/[a-z_]+\.fnt)\x08\x75\xf1\x66\xeb(..)(fonts/[a-z_]+\.fnt)', re.S)
RU_FONT = re.compile(rb'\x08\x75\xf1\x66\xeb..fonts/japanese_', re.S)


class PatchError(Exception):
    pass


# ---------------------------------------------------------------- locating things
def is_game_dir(p):
    return p and os.path.isfile(os.path.join(p, 'LANoire.exe')) and os.path.isfile(os.path.join(p, 'final', 'pc', 'out.wad.pc'))


def steam_libraries():
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\Valve\Steam') as k:
            steam = winreg.QueryValueEx(k, 'SteamPath')[0]
    except OSError:
        return []
    libs = [steam]
    vdf = os.path.join(steam, 'steamapps', 'libraryfolders.vdf')
    if os.path.isfile(vdf):
        libs += [p.replace('\\\\', '\\') for p in re.findall(r'"path"\s+"([^"]+)"', open(vdf, encoding='utf-8', errors='replace').read())]
    return libs


def rockstar_folders():
    """InstallFolder of everything the Rockstar Games Launcher installed."""
    import winreg
    out = []
    try:
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r'SOFTWARE\WOW6432Node\Rockstar Games') as root:
            for i in range(winreg.QueryInfoKey(root)[0]):
                try:
                    with winreg.OpenKey(root, winreg.EnumKey(root, i)) as k:
                        out.append(winreg.QueryValueEx(k, 'InstallFolder')[0])
                except OSError:
                    pass
    except OSError:
        pass
    return out


def find_game(arg):
    cands = [arg, os.path.dirname(ROOT), ROOT]
    cands += [os.path.join(l, 'steamapps', 'common', 'L.A.Noire') for l in steam_libraries()]
    cands += rockstar_folders()
    cands.append(os.path.join(os.environ.get('ProgramFiles', r'C:\Program Files'), 'Rockstar Games', 'L.A. Noire'))
    for c in cands:
        if is_game_dir(c): return os.path.abspath(c)
    print('L.A. Noire 설치 폴더를 찾지 못했습니다. (이 패치 폴더를 게임 폴더 안에 넣으면 다음부터 묻지 않습니다)')
    p = input('LANoire.exe가 있는 폴더 경로를 입력하세요: ').strip().strip('"')
    if is_game_dir(p): return os.path.abspath(p)
    raise PatchError('입력한 폴더에 LANoire.exe 또는 final\\pc\\out.wad.pc가 없습니다.')


def documents_dir():
    buf = ctypes.create_unicode_buffer(260)
    if ctypes.windll.shell32.SHGetFolderPathW(None, 5, None, 0, buf) == 0:  # CSIDL_PERSONAL
        return buf.value
    return os.path.join(os.path.expanduser('~'), 'Documents')


def settings_path():
    return os.path.join(documents_dir(), 'Rockstar Games', 'L.A. Noire', 'settings.ini')


def game_running():
    try:
        import subprocess
        out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq LANoire.exe'], capture_output=True, text=True).stdout
        return 'LANoire.exe' in out
    except OSError:
        return False


# ---------------------------------------------------------------- undoing v1.1 and older (they patched final/pc)
def restore(pc, src_dir):
    for name in FULL_COPY:
        src = os.path.join(src_dir, name)
        if os.path.exists(src): shutil.copyfile(src, pc + name)
    for name in BIG_SOURCES:
        meta = os.path.join(src_dir, name + '.tail.json')
        if not os.path.exists(meta): continue
        m = json.load(open(meta))
        table = open(os.path.join(src_dir, name + '.tail'), 'rb').read()
        with open(pc + name, 'r+b') as f:
            f.seek(m['table_off']); f.write(table); f.truncate(m['size'])


def wad_is_patched(path):
    d, ents, names, _ = wad_read(path)
    i = names.index(ROOT_ATB)
    return bool(RU_FONT.search(d[ents[i][1]:ents[i][1] + ents[i][2]]))


def set_language(lang):
    p = settings_path()
    if not os.path.exists(p):
        print(f'  settings.ini가 없습니다({p}). 게임을 한 번 실행했다가 끈 뒤 다시 설치해 주세요.')
        return False
    txt = open(p, encoding='utf-8', errors='replace').read()
    new = re.sub(r'(?m)^Language:.*$', 'Language:' + lang, txt)
    if 'Language:' not in new: new = new.replace('[LANSettings]', '[LANSettings]\nLanguage:' + lang, 1)
    open(p, 'w', encoding='utf-8').write(new)
    print(f'  게임 언어 설정 -> {lang}')
    return True


# ---------------------------------------------------------------- patching
def key(en):
    return hashlib.sha1(en.encode('utf-8')).hexdigest()[:12]


def patch_atb(blob, tr, by_id, stats):
    repl = {}
    for r in atbstr.records(blob):
        en = atbstr.text(blob, r['fields']['en'])
        if r['id'] in by_id:  # e.g. Japan-only film reel titles whose English text is just [BLANK]
            repl[r['start']] = by_id[r['id']]; stats['korean'] += 1; continue
        ko = tr.get(key(en))
        if ko is None or sorted(TAG.findall(ko)) != sorted(TAG.findall(en)):
            ko = en; stats['english'] += 1
        else:
            stats['korean'] += 1
        repl[r['start']] = ko
    return atbstr.patch(blob, repl, SLOT)[0]


def patch_fonts(blob):
    out = bytearray(); last = 0
    for m in FONT_JA.finditer(blob):
        ja = m.group(2)
        out += blob[last:m.start(3)] + struct.pack('<H', len(ja)) + ja
        last = m.end(4)
    return bytes(out + blob[last:])


def patch_notebook(dds):
    """Put the prebuilt Korean 16-byte DXT5 blocks on the 512x512 English notebook texture."""
    if len(dds) != 128 + 512 * 512 or dds[84:88] != b'DXT5':
        raise PatchError('지원하지 않는 게임 버전입니다. (수첩 이미지 형식이 다릅니다)')
    out = bytearray(dds)
    for i, block in struct.iter_unpack('<I16s', open(os.path.join(DATA, 'notebook_ko.bin'), 'rb').read()):
        out[128 + 16 * i:144 + 16 * i] = block
    return bytes(out)


def find_existing_backup(game):
    """Search sibling folders (e.g. previous v1.0 folder) or game folder for an unpatched backup."""
    search_roots = []
    parent = os.path.dirname(ROOT)
    if parent and os.path.isdir(parent):
        search_roots.append(parent)
    if game and os.path.isdir(game):
        search_roots.append(game)
    cands = [BACKUP]
    for base in search_roots:
        cands.append(os.path.join(base, 'backup'))
        try:
            for name in sorted(os.listdir(base), reverse=True):
                p = os.path.join(base, name, 'backup')
                if os.path.abspath(p) != os.path.abspath(BACKUP) and os.path.isdir(p):
                    cands.append(p)
        except OSError:
            pass
    for c in cands:
        wad = os.path.join(c, 'out.wad.pc')
        cases = os.path.join(c, 'cases.big.pc')
        if os.path.isfile(wad) and os.path.isfile(cases):
            try:
                if not wad_is_patched(wad):
                    return c
            except Exception:
                pass
    return None


def restore_old_install(game, pc):
    """Put originals back if an older version patched final/pc. Returns False if no backup is left."""
    if not wad_is_patched(pc + 'out.wad.pc'): return True
    src = find_existing_backup(game)
    if not src: return False
    print(f'  이전 버전이 수정한 원본 파일 복구 ({src})')
    restore(pc, src)
    return True


def is_asi_loader(path):
    d = open(path, 'rb').read()
    return any('Ultimate-ASI-Loader'.encode(enc) in d for enc in ('ascii', 'utf-16-le'))


def install(game):
    pc = os.path.join(game, 'final', 'pc') + os.sep
    out = os.path.join(game, 'update', 'final', 'pc') + os.sep
    dll = os.path.join(game, 'dinput8.dll')
    if os.path.exists(dll) and not is_asi_loader(dll):
        raise PatchError('게임 폴더에 다른 모드의 dinput8.dll이 있어 설치할 수 없습니다. 그 모드를 제거한 뒤 다시 실행해 주세요.')
    data = json.load(open(os.path.join(DATA, 'translation.json'), encoding='utf-8'))
    tr, by_id = data['strings'], data['by_id']

    print('[1/4] 게임 파일 복사 (원본은 수정하지 않습니다)')
    if not restore_old_install(game, pc):
        print('  ※ 이전 버전이 수정한 원본의 백업을 찾지 못했습니다. 한글패치는 그대로 설치됩니다.')
        print('    원본까지 되돌리려면 Steam 무결성 검사를 하거나 락스타 런처를 다시 시작하세요.')
    os.makedirs(out, exist_ok=True)
    size = lambda d: sum(os.path.getsize(d + n) for n in ALL_FILES if os.path.exists(d + n))
    need = size(pc) + 100_000_000 - size(out)  # 100 MB: room for the appended Korean entries
    if shutil.disk_usage(out).free < need:
        raise PatchError(f'디스크 공간이 부족합니다. {need / 1e9:.1f} GB가 더 필요합니다.')
    for name in ALL_FILES: shutil.copyfile(pc + name, out + name)
    pc = out
    stats = dict(korean=0, english=0)

    print('[2/4] UI 텍스트와 폰트 패치 (out.wad.pc)')
    d, ents, names, tail = wad_read(pc + 'out.wad.pc')
    def wget(n):
        i = names.index(n); return d[ents[i][1]:ents[i][1] + ents[i][2]]
    repl = {ROOT_ATB: patch_fonts(patch_atb(wget(ROOT_ATB), tr, by_id, stats))}
    for f in FONTS:
        repl['out/fonts/' + f] = open(os.path.join(DATA, 'fonts', f), 'rb').read()
    for n in names:  # Cyrillic UI artwork -> English artwork
        if '/russian/' in n and n.replace('/russian/', '/english/') in names:
            repl[n] = wget(n.replace('/russian/', '/english/'))
    repl[NOTEBOOK] = patch_notebook(repl[NOTEBOOK])
    wad_write(pc + 'out.wad.pc', d, ents, names, tail, repl)
    del d

    print('[3/4] 대사·자막 패치 (cases / dlc)')
    for bn in BIG_SOURCES:
        b = bigpc.Big(pc + bn); mods = {}
        for e in b.entries:
            if b.read(e, first_only=True)[:4] != b'ATB\x04': continue
            blob = b.read(e)
            new = patch_atb(blob, tr, by_id, stats)
            if new != blob: mods[e.hash] = new
        b.f.close()
        if mods: bigpc.append_entries(pc + bn, mods)
        print(f'  {bn}')

    print('[4/4] 로더(dinput8.dll) 설치, 게임 언어 설정')
    if not os.path.exists(dll): shutil.copyfile(LOADER, dll)
    ok = set_language('Russian')
    print(f"\n완료: 한국어 {stats['korean']}줄 적용 (영어 유지 {stats['english']}줄)")
    if not ok: print('※ settings.ini를 찾지 못해 언어 설정은 하지 못했습니다.')


def uninstall(game):
    pc = os.path.join(game, 'final', 'pc') + os.sep
    update = os.path.join(game, 'update')
    print('한글 파일 제거 중...')
    for name in ALL_FILES:
        p = os.path.join(update, 'final', 'pc', name)
        if os.path.exists(p): os.remove(p)
    for d in (os.path.join(update, 'final', 'pc'), os.path.join(update, 'final'), update):
        if os.path.isdir(d) and not os.listdir(d): os.rmdir(d)
    # keep the loader if it is not ours or other mods still use it
    dll = os.path.join(game, 'dinput8.dll')
    others = [update, os.path.join(game, 'scripts'), os.path.join(game, 'plugins')]
    if (os.path.exists(dll) and open(dll, 'rb').read() == open(LOADER, 'rb').read()
            and not any(map(os.path.exists, others)) and not glob.glob(os.path.join(glob.escape(game), '*.asi'))):
        os.remove(dll)
    set_language('English')
    if not restore_old_install(game, pc):
        raise PatchError('이전 버전이 수정한 원본의 백업이 없습니다. Steam 무결성 검사를 하거나 락스타 런처를 다시 시작해 복구해 주세요.')
    print('\n완료: 원래 영어 상태로 되돌렸습니다.')


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'install'
    try:
        game = find_game(sys.argv[2] if len(sys.argv) > 2 else None)
        print(f'게임 폴더: {game}\n')
        if game_running(): raise PatchError('게임이 실행 중입니다. 게임과 PlayLAN을 완전히 종료한 뒤 다시 실행해 주세요.')
        {'install': install, 'uninstall': uninstall}[cmd](game)
    except PatchError as e:
        print(f'\n[오류] {e}'); sys.exit(1)
    except PermissionError as e:
        # exit code 5 (= ERROR_ACCESS_DENIED) makes the .bat relaunch itself as administrator
        print(f'\n[오류] 파일에 쓸 수 없습니다: {e.filename}\n게임이 실행 중이거나 관리자 권한이 필요합니다.'); sys.exit(5)


if __name__ == '__main__':
    main()
