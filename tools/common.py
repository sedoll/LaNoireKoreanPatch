import os, re, sys
from wad import wad_read, wad_write

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

BIG_SOURCES = ['cases.big.pc'] + [f'dlc.dlc{i}.big.pc' for i in (1, 2, 3, 4, 5, 6, 8, 9)]
ROOT_ATB = 'out/attribute/root.atb.pc'


def is_game_dir(p):
    return bool(p) and os.path.isfile(os.path.join(p, 'LANoire.exe')) and os.path.isfile(os.path.join(p, 'final', 'pc', 'out.wad.pc'))


def steam_libraries():
    if os.name != 'nt':
        return []
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\Valve\Steam') as k:
            steam = winreg.QueryValueEx(k, 'SteamPath')[0]
    except OSError:
        return []
    libs = [steam]
    vdf = os.path.join(steam, 'steamapps', 'libraryfolders.vdf')
    if os.path.isfile(vdf):
        txt = open(vdf, encoding='utf-8', errors='replace').read()
        libs += [p.replace('\\\\', '\\') for p in re.findall(r'"path"\s+"([^"]+)"', txt)]
    return libs


def find_game(hint=None):
    cands = [
        hint,
        os.environ.get('LANOIRE_DIR'),
        r'D:\SteamLibrary\steamapps\common\L.A.Noire',
        r'C:\Program Files (x86)\Steam\steamapps\common\L.A.Noire',
    ] + [os.path.join(lib, 'steamapps', 'common', 'L.A.Noire') for lib in steam_libraries()]
    for c in cands:
        if is_game_dir(c):
            return os.path.abspath(c)
    return None


def game_paths(hint=None):
    game = find_game(hint)
    if not game:
        raise FileNotFoundError(
            'L.A. Noire 설치 폴더를 찾지 못했습니다.\n'
            '--game "C:\\경로\\L.A.Noire" 옵션을 주거나 환경 변수 LANOIRE_DIR을 설정하세요.'
        )
    pc = os.path.join(game, 'final', 'pc') + os.sep
    return game, pc, os.path.join(pc, 'out.wad.pc')


GAME = find_game() or r'D:/SteamLibrary/steamapps/common/L.A.Noire'
PC = os.path.join(GAME, 'final', 'pc') + os.sep
WAD = os.path.join(PC, 'out.wad.pc')
