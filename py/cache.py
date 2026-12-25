import urllib.request, os, shutil, filecmp, re, config

# global data
dexMod = False
movesMod = False
itemsMod = False
abilityMod = False
tiersMod = False
iconURLs = False
spriteURLs = False
searchData = False

__data_files = ['abilities.ts', 'formats-data.ts', 'items.ts', 'learnsets.ts', 'moves.ts', 'pokedex.ts']
__data_files_special = ['text-abilities.ts', 'text-items.ts', 'text-moves.ts']

def download():
    if not os.path.isdir('_cache'):
        os.mkdir('_cache')
    if not os.path.isdir('_cache/.tmp'):
        os.mkdir('_cache/.tmp')
    if not os.path.isdir('_cache/.tmp/base'):
        os.mkdir('_cache/.tmp/base')
    if not os.path.isdir(f'_cache/.tmp/{config.mod}'):
        os.mkdir(f'_cache/.tmp/{config.mod}')
    for f in __data_files:
        print(f'- {f.replace('.ts', '')}')
        urllib.request.urlretrieve(__data_url(f), f'_cache/.tmp/base/{f}')
        urllib.request.urlretrieve(__data_url(f, config.mod), f'_cache/.tmp/{config.mod}/{f}')
    for f in __data_files_special: # convert to proper URL format before download
        f_url = f.replace('-', '/')
        print(f'- {f.replace('.ts', '')}')
        urllib.request.urlretrieve(__data_url(f_url), f'_cache/.tmp/base/{f}')

def compare():
    if not os.path.isdir('_cache/base') or not os.path.isdir(f'_cache/{config.mod}'):
        __init_copy()
        return True
    change = False
    for n in ['base', config.mod]:
        m_data = filecmp.cmpfiles(f'_cache/.tmp/{n}', f'_cache/{n}', __data_files)
        if len(m_data[1]) > 0:
            print(f'{n} data update: {', '.join([s.replace('.ts', '') for s in m_data[1]])}')
            for f in m_data[1]:
                shutil.copyfile(f'_cache/.tmp/{n}/{f}', f'_cache/{n}/{f}')
            change = True
    return change

def icons(dex):
    iconIndexes = __pokemon_icon_indexes()
    icons = {}
    counter = 0
    for name, data in dex.items():
        counter += 1
        print(f'- dex icons {counter}/{len(dex)}', end='\r')
        try: # custom mod icon
            url = __custom_sprite_url(name, True)
            urllib.request.urlopen(url)
            icons[name] = url
        except: # default showdown icon sheet index
            num = data.get('num', 0)
            if num < 1 or num > 1025:
                num = 0 # unknown/invalid icon
            icons[name] = iconIndexes.get(name, num)
    print(f'- dex icons {counter}/{len(dex)}')
    return icons

def __pokemon_icon_indexes():
    # Showdown overrides icon sheet indexes for formes that don't use their dex num
    url = 'https://raw.githubusercontent.com/smogon/pokemon-showdown-client/master/play.pokemonshowdown.com/src/battle-dex-data.ts'
    try:
        ts_data = urllib.request.urlopen(url).read().decode('utf-8')
    except:
        print('- warning: could not fetch showdown icon indexes, using dex nums only')
        return {}
    start = ts_data.find('export const BattlePokemonIconIndexes:')
    if start == -1:
        return {}
    ts_data = ts_data[start:]
    ts_data = ts_data[ts_data.find('{'):ts_data.find('};')]
    indexes = {}
    for line in ts_data.split('\n'):
        match = re.match(r'\s*([a-z0-9]+):\s*(?:(\d+)\s*\+\s*)?(\d+),', line)
        if match:
            offset = int(match.group(2)) if match.group(2) else 0
            indexes[match.group(1)] = offset + int(match.group(3))
    return indexes

def sprites(dex):
    urls = {}
    counter = 0
    for name, data in dex.items():
        counter += 1
        print(f'- dex sprites {counter}/{len(dex)}', end='\r')
        try:
            url = __custom_sprite_url(name)
            urllib.request.urlopen(url)
        except:
            url = __smogon_sprite_url(name)
        urls[name] = url
    print(f'- dex sprites {counter}/{len(dex)}')
    return urls

def __showdown_mon_url_format(mon, isIcon=True):
    # specific
    if isIcon:
        if 'mrmime' in mon:
            mon = mon.replace('mrmime', 'mr-mime')
        elif 'tauros' in mon and 'combat' in mon:
            mon = mon.replace('combat', '-combat')
        elif 'tauros' in mon and 'blaze' in mon:
            mon = mon.replace('blaze', '-blaze')
        elif 'tauros' in mon and 'aqua' in mon:
            mon = mon.replace('aqua', '-aqua')
        elif mon == 'nidoranf':
            mon = 'nidoran-f'
        elif mon == 'nidoranm':
            mon = 'nidoran-m'
        elif mon == 'hooh':
            mon = 'ho-oh'
        elif mon == 'mimejr':
            mon = 'mime-jr'
        elif mon == 'porygonz':
            mon = 'porygon-z'
        elif mon == 'mrrime':
            mon = 'mr-rime'
    if mon == 'ursalunabloodmoon':
        mon = 'ursaluna-bloodmoon'
    # regional
    if 'alola' in mon:
        mon = mon.replace('alola', '-alola')
    elif 'galar' in mon:
        mon = mon.replace('galar', '-galar')
    elif 'hisui' in mon:
        mon = mon.replace('hisui', '-hisui')
    elif 'paldea' in mon:
        mon = mon.replace('paldea', '-paldea')
    return mon

def __smogon_sprite_url(mon):
    mon = __showdown_mon_url_format(mon, False)
    return f'https://play.pokemonshowdown.com/sprites/gen5/{mon}.png'

def __custom_sprite_url(mon, icon=False):
    mon = __showdown_mon_url_format(mon, False)
    return f'{config.sprite_url}/{config.mod}/{'icons' if icon else 'front'}/{mon}.png'

def __data_url(file, mod=False):
    return f'https://raw.githubusercontent.com/{config.repo}/master/data/{f'mods/{mod}/{file}' if mod else file}'

def __init_copy():
    if not os.path.isdir('_cache/base'):
        os.mkdir('_cache/base')
    if not os.path.isdir(f'_cache/{config.mod}'):
        os.mkdir(f'_cache/{config.mod}')
    for f in __data_files:
        if not os.path.isfile(f'_cache/base/{f}'):
            shutil.copyfile(f'_cache/.tmp/base/{f}', f'_cache/base/{f}')
        if not os.path.isfile(f'_cache/{config.mod}/{f}'):
            shutil.copyfile(f'_cache/.tmp/{config.mod}/{f}', f'_cache/{config.mod}/{f}')
    for f in __data_files_special:
        if not os.path.isfile(f'_cache/base/{f}'):
            shutil.copyfile(f'_cache/.tmp/base/{f}', f'_cache/base/{f}')
