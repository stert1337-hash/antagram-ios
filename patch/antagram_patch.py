#!/usr/bin/env python3
"""Antagram: переделка teamgram-ios под наш сервер и наш бренд.
Запуск: python3 antagram_patch.py <путь к исходникам> <адрес сервера> <порт>"""
import json, os, re, sys, glob, shutil

src, host, port = sys.argv[1], sys.argv[2], sys.argv[3]
here = os.path.dirname(os.path.abspath(__file__))
os.chdir(src)

def edit(path, fn, must=True):
    s = open(path, encoding='utf-8', newline='').read()
    n = fn(s)
    if n == s and must:
        sys.exit(f'ANTAGRAM PATCH: ничего не изменилось в {path}')
    open(path, 'w', encoding='utf-8', newline='').write(n)
    print('patched', path)

# 1. Адрес нашего сервера вместо демо-сервера Teamgram
def server(s):
    s = s.replace('"43.155.11.190"', f'"{host}"')
    s = re.sub(r'port:\s*10443', f'port: {int(port)}', s)
    return s
edit('submodules/TelegramCore/Sources/Network/Network.swift', server)

# 2. Название приложения: Teamgram/Telegram -> Antagram (только видимые строки в plist)
def build_file(s):
    s = s.replace('<string>Teamgram</string>', '<string>Antagram</string>')
    s = s.replace('<string>Telegram</string>', '<string>Antagram</string>')
    s = s.replace('Teamgram stores', 'Antagram stores')
    if 'entitlements_validation' not in s:
        s = re.sub(r'(ios_application\(\r?\n    name = "Telegram",)(\r?\n)', r'\1\2    entitlements_validation = "skip",\2', s, count=1)
    return s
edit('Telegram/BUILD', build_file)

# 3. Видимые строки интерфейса (локализации): Teamgram -> Antagram
n = 0
for f in glob.glob('Telegram/Telegram-iOS/**/*.strings', recursive=True) + glob.glob('Telegram/Telegram-iOS/**/*.stringsdict', recursive=True):
    try:
        s = open(f, encoding='utf-8', newline='').read()
    except UnicodeDecodeError:
        continue
    if 'Teamgram' in s:
        open(f, 'w', encoding='utf-8', newline='').write(s.replace('Teamgram', 'Antagram')); n += 1
print('strings files patched:', n)

# 4. Иконка: белый муравей на оранжевом фоне
icon_dir = 'Telegram/Telegram-iOS/Telegram.icon'
if os.path.isdir(icon_dir):
    svg = open(os.path.join(here, 'icon', 'Plane.svg'), encoding='utf-8').read()
    for f in glob.glob(icon_dir + '/Assets/*.svg'):
        if os.path.basename(f).lower().startswith('plane'):
            open(f, 'w', encoding='utf-8').write(svg); print('icon', f)
    def colors(s):
        s = re.sub(r'"display-p3:[0-9.]+,[0-9.]+,[0-9.]+,1\.00000",\s*"srgb:[0-9.]+,[0-9.]+,[0-9.]+,1\.00000"',
                   '"display-p3:0.96863,0.65882,0.21176,1.00000",\n                  "srgb:0.87843,0.49412,0.09804,1.00000"', s, count=1)
        s = re.sub(r'"automatic-gradient" : "srgb:[0-9.,]+"', '"automatic-gradient" : "srgb:0.93725,0.61176,0.16863,1.00000"', s, count=1)
        return s
    edit(icon_dir + '/icon.json', colors, must=False)
# 4b. Значки на выбор (Оформление -> Иконка приложения): стили Telegram с нашим муравьём.
#     Готовые PNG лежат в icon/alticons/<Имя>.alticon/ (те же имена и размеры, что в приложении).
alt_src = os.path.join(here, 'icon', 'alticons')
if os.path.isdir(alt_src):
    n_alt = 0
    for folder in sorted(os.listdir(alt_src)):
        dst = os.path.join('Telegram/Telegram-iOS', folder)
        if not os.path.isdir(dst):
            print('alticon: нет папки', dst); continue
        for f in sorted(os.listdir(os.path.join(alt_src, folder))):
            if f.lower().endswith('.png'):
                shutil.copyfile(os.path.join(alt_src, folder, f), os.path.join(dst, f)); n_alt += 1
    print('alticons copied:', n_alt)
# «Основная» в списке значков = наш основной значок (оранжевый): выбрать её — вернуть значок по умолчанию
def app_delegate(s):
    return s.replace('PresentationAppIcon(name: "BlueIcon", imageName: "BlueIcon", isDefault: buildConfig.isAppStoreBuild)',
                     'PresentationAppIcon(name: "BlueIcon", imageName: "BlueIcon", isDefault: true)')
edit('submodules/TelegramUI/Sources/AppDelegate.swift', app_delegate, must=False)

# 5. Сборка без подписи (как в рабочем пайплайне 13.0): Make.py и BuildConfiguration.py
def make_py(s):
    nl = '\r\n' if '\r\n' in s else '\n'
    t = s.replace('\r\n', '\n')
    if 'self.disable_extensions = False' not in t:
        t = t.replace('        self.disable_provisioning_profiles = False\n', '        self.disable_provisioning_profiles = False\n        self.disable_extensions = False\n', 1)
        t = t.replace("        if self.disable_provisioning_profiles:\n            combined_arguments += ['--//Telegram:disableProvisioningProfiles']\n",
                      "        if self.disable_provisioning_profiles:\n            combined_arguments += ['--//Telegram:disableProvisioningProfiles']\n\n        if self.disable_extensions:\n            combined_arguments += ['--//Telegram:disableExtensions']\n")
    t = t.replace("    if codesigning_data.aps_environment is None:\n        print('Could not find a valid aps-environment entitlement in the provided provisioning profiles')\n        sys.exit(1)\n",
                  "    if codesigning_data.aps_environment is None:\n        if getattr(arguments, 'disableProvisioningProfiles', False) or not build_configuration.team_id:\n            codesigning_data.aps_environment = ''\n            print('TelegramBuild: no aps-environment (unsigned build)')\n        else:\n            print('Could not find a valid aps-environment entitlement in the provided provisioning profiles')\n            sys.exit(1)\n", 1)
    t = t.replace("    bazel_command_line.set_split_swiftmodules(arguments.enableParallelSwiftmoduleGeneration)\n\n    bazel_command_line.invoke_build()\n",
                  "    bazel_command_line.set_split_swiftmodules(arguments.enableParallelSwiftmoduleGeneration)\n\n    if getattr(arguments, 'disableProvisioningProfiles', False):\n        bazel_command_line.disable_provisioning_profiles = True\n    if getattr(arguments, 'xcodeManagedCodesigning', False) or getattr(arguments, 'disableExtensions', False):\n        bazel_command_line.disable_extensions = True\n\n    bazel_command_line.invoke_build()\n", 1)
    marker = "    buildParser = subparsers.add_parser('build', help='Build the app')\n"
    i = t.find(marker)
    seg_end = t.find("subparsers.add_parser(", i + len(marker))
    if i >= 0 and "'--disableExtensions'" not in t[i:seg_end]:
        j = t.find("    add_project_and_build_common_arguments(buildParser)\n", i)
        ins = "    add_project_and_build_common_arguments(buildParser)\n    buildParser.add_argument('--disableProvisioningProfiles', action='store_true', default=False, help='Unsigned build without provisioning profiles.')\n    buildParser.add_argument('--disableExtensions', action='store_true', default=False, help='Do not build app extensions.')\n"
        t = t[:j] + ins + t[j + len("    add_project_and_build_common_arguments(buildParser)\n"):]
    for need in ("self.disable_extensions = False", "--//Telegram:disableExtensions", "unsigned build", "bazel_command_line.disable_extensions = True", "'--disableExtensions', action"):
        if need not in t:
            sys.exit('ANTAGRAM PATCH: Make.py не пропатчен: ' + need)
    return t.replace('\n', nl)
edit('build-system/Make/Make.py', make_py)

def build_cfg(s):
    nl = '\r\n' if '\r\n' in s else '\n'
    t = s.replace('\r\n', '\n')
    old = "            profile_name = profile_dict['Entitlements']['application-identifier']\n\n"
    new = old + "            if not team_id:\n                base = file_name[:-len('.mobileprovision')]\n                shutil.copyfile(file_path, destination_path + '/' + base + '.mobileprovision')\n                continue\n\n"
    if 'if not team_id:' not in t:
        t = t.replace(old, new, 1)
    return t.replace('\n', nl)
edit('build-system/Make/BuildConfiguration.py', build_cfg)
print('ANTAGRAM PATCH OK')
