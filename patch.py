"""Rebrands a RustDesk checkout as NAHEE-DRIVER. Run from the root of the checkout."""
import pathlib
import shutil

# shortcut: no space, RustDesk's installer rejects names with one (validate_install_app_name)
NAME = "NAHEE-DRIVER"
LOWER = NAME.lower()
BUNDLE_ID = "com.naheedriver.app"

EDITS = [
    ("libs/hbb_common/src/config.rs",
     'APP_NAME: RwLock<String> = RwLock::new("RustDesk"',
     f'APP_NAME: RwLock<String> = RwLock::new("{NAME}"'),
    # Windows
    ("libs/portable/Cargo.toml", 'ProductName = "RustDesk"', f'ProductName = "{NAME}"'),
    ("libs/portable/Cargo.toml", 'FileDescription = "RustDesk Remote Desktop"', f'FileDescription = "{NAME}"'),
    ("libs/portable/Cargo.toml", 'OriginalFilename = "rustdesk.exe"', f'OriginalFilename = "{NAME}.exe"'),
    ("libs/portable/src/main.rs", 'APP_PREFIX: &str = "rustdesk"', f'APP_PREFIX: &str = "{LOWER}"'),
    ("flutter/windows/runner/Runner.rc", '"RustDesk Remote Desktop"', f'"{NAME}"'),
    ("flutter/windows/runner/Runner.rc", '"ProductName", "RustDesk"', f'"ProductName", "{NAME}"'),
    ("flutter/windows/runner/Runner.rc", '"rustdesk.exe"', f'"{NAME}.exe"'),
    # macOS
    ("build.py", "Release/RustDesk.app/Contents/MacOS/')", f"Release/{NAME}.app/Contents/MacOS/')"),
    ("flutter/macos/Runner/Configs/AppInfo.xcconfig", "PRODUCT_NAME = RustDesk", f"PRODUCT_NAME = {NAME}"),
    ("flutter/macos/Runner/Info.plist", "<string>com.carriez.rustdesk</string>", f"<string>{BUNDLE_ID}</string>"),
    ("flutter/macos/Runner/Info.plist", "<string>rustdesk</string>", f"<string>{LOWER}</string>"),
    # Korean whatever the computer's language is, until another one is picked in the settings
    ("src/lang.rs", "let mut lang = saved_lang.to_lowercase();",
     'let mut lang = if saved_lang.is_empty() { "ko".to_owned() } else { saved_lang.to_lowercase() };'),
    ("flutter/macos/Runner/Info.plist", "Capture video from the camera for the purpose of remote camera viewing.",
     "원격에서 카메라 화면을 볼 때 카메라를 사용합니다."),
    ("flutter/macos/Runner/Info.plist", "Record the sound from microphone for the purpose of the remote desktop.",
     "원격 연결에서 소리를 전달할 때 마이크를 사용합니다."),
    ("src/platform/privileges_scripts/install.scpt", "RustDesk wants to install daemon and agent",
     "RustDesk 서비스를 설치하려고 합니다"),
    ("src/platform/privileges_scripts/uninstall.scpt", "RustDesk wants to unload daemon",
     "RustDesk 서비스를 끄려고 합니다"),
    ("src/lang/ko.rs", "    ].iter().cloned().collect();",
     '        ("Requesting account auth", "로그인 창을 여는 중입니다"),\n'
     '        ("Waiting account auth", "브라우저에서 로그인해 주세요"),\n'
     '        ("Login account auth", "로그인하는 중입니다"),\n    ].iter().cloned().collect();'),
    # The public server sends this one in English
    ("flutter/lib/common.dart", "    if (text.indexOf('Failed') == 0 && text.indexOf(': ') > 0) {",
     "    if (text.contains('log in before connecting')) {\n"
     "      return '연결을 거는 쪽에서 먼저 로그인해야 합니다. 무료입니다.\\n\\n'\n"
     "          '1. 첫 화면 오른쪽 위 메뉴(≡)를 누릅니다.\\n'\n"
     "          '2. \"계정\"에서 \"로그인\"을 누릅니다.\\n'\n"
     "          '3. Google 계정으로 로그인한 뒤 다시 연결합니다.';\n    }\n"
     "    if (text.indexOf('Failed') == 0 && text.indexOf(': ') > 0) {"),
    # Maker credit. RustDesk stays named and its copyright stays: the AGPL requires both.
    ("src/lang/ko.rs", '"RustDesk 제공"', '"제작 @toy_stark · RustDesk 기반"'),
    ("src/lang/ko.rs", '("Slogan_tip", "', '("Slogan_tip", "제작: @toy_stark\\n'),
    ("flutter/lib/common.dart", "?.copyWith(fontSize: 9, decoration: TextDecoration.underline),",
     "?.copyWith(fontSize: 11, decoration: TextDecoration.underline),"),
    ("flutter/windows/runner/Runner.rc", '"CompanyName", "Purslane Tech Pte. Ltd."', '"CompanyName", "@toy_stark"'),
    # Program name in the title bar of the main and install windows
    ("flutter/lib/desktop/widgets/tabbar_widget.dart", '"RustDesk",', '"NAHEE DRIVER",'),
    ("flutter/lib/desktop/widgets/tabbar_widget.dart", "offstage: kUseCompatibleUiMode || isMacOS,",
     "offstage: kUseCompatibleUiMode || (isMacOS && !showTitle),"),
    ("flutter/lib/desktop/pages/desktop_tab_page.dart", "controller: tabController,",
     "controller: tabController,\n              showTitle: true,"),
    ("flutter/lib/desktop/pages/install_page.dart", "DesktopTab(controller: tabController)",
     "DesktopTab(controller: tabController, showTitle: true)"),
    # Password before installing on Windows, see overlay/flutter/lib/install_password.dart
    ("flutter/lib/desktop/pages/install_page.dart", "import 'package:flutter_hbb/common.dart';",
     "import 'package:flutter_hbb/common.dart';\nimport 'package:flutter_hbb/install_password.dart';"),
    ("flutter/lib/desktop/pages/install_page.dart", "if (!mounted || !confirmed) return;",
     "if (!mounted || !confirmed) return;\n      if (!await confirmInstallPassword(this.context)) return;"),
    ("flutter/lib/desktop/pages/install_page.dart", "? () => bind.installRunWithoutInstall()",
     "? () async {\n                                if (await confirmInstallPassword(context)) {\n"
     "                                  bind.installRunWithoutInstall();\n                                }\n                              }"),
    # The "set up your own server" notice means nothing to the people using this
    ("flutter/lib/desktop/pages/connection_page.dart", "if (!isIncomingOnly) setupServerWidget(),", ""),
    # Pictures, see overlay/flutter/lib/status_picture.dart
    ("flutter/lib/desktop/pages/connection_page.dart", "import 'package:flutter_hbb/consts.dart';",
     "import 'package:flutter_hbb/consts.dart';\nimport 'package:flutter_hbb/status_picture.dart';"),
    ("flutter/lib/desktop/pages/connection_page.dart", "Flexible(child: _buildRemoteIDTextField(context)),",
     "Flexible(child: _buildRemoteIDTextField(context)),\n"
     "                statusPicture('main', width: null, height: 172)?.marginOnly(left: 24) ??\n"
     "                    const SizedBox(),"),
    ("flutter/lib/common.dart", "import 'package:flutter_hbb/main.dart';",
     "import 'package:flutter_hbb/main.dart';\nimport 'package:flutter_hbb/status_picture.dart';"),
    ("flutter/lib/common.dart", "      String? tag}) {",
     "      String? tag}) {\n    final picture = text == translate('Connecting...') ? statusPicture('connecting') : null;"),
    ("flutter/lib/common.dart", "constraints: const BoxConstraints(maxWidth: 240),",
     "constraints: BoxConstraints(maxWidth: picture == null ? 240 : 480),"),
    ("flutter/lib/common.dart", "const Center(child: CircularProgressIndicator()),",
     "picture ?? const Center(child: CircularProgressIndicator()),"),
    ("flutter/lib/models/model.dart", "import 'package:flutter_hbb/consts.dart';",
     "import 'package:flutter_hbb/consts.dart';\nimport 'package:flutter_hbb/status_picture.dart';"),
    ("flutter/lib/models/model.dart", "      ffiModel.waitForFirstImage.value = false;",
     "      ffiModel.waitForFirstImage.value = false;\n      showConnectedPicture();"),
    ("flutter/lib/models/server_model.dart", "import 'package:flutter_hbb/main.dart';",
     "import 'package:flutter_hbb/main.dart';\nimport 'package:flutter_hbb/status_picture.dart';"),
    # The window that holds the popup minimizes itself after this many seconds
    ("flutter/lib/models/server_model.dart", "cmHiddenTimer = Timer(const Duration(seconds: 3), () {",
     "showStartPopup();\n      cmHiddenTimer = Timer(const Duration(seconds: 6), () {"),
]
# macOS menu bar
XIB = "flutter/macos/Runner/Base.lproj/MainMenu.xib"
MENU = {
    "About APP_NAME": f"{NAME}에 관하여", "Preferences…": "설정…", "Services": "서비스", "Hide APP_NAME": f"{NAME} 가리기",
    "Hide Others": "기타 가리기", "Show All": "모두 보기", "Quit APP_NAME": f"{NAME} 종료", "APP_NAME": NAME,
    "Edit": "편집", "Undo": "실행 취소", "Redo": "실행 복귀", "Cut": "오려두기", "Copy": "복사하기", "Paste": "붙여넣기",
    "Paste and Match Style": "붙여넣고 스타일 일치시킴", "Delete": "삭제", "Select All": "전체 선택",
    "Find": "찾기", "Find…": "찾기…", "Find and Replace…": "찾아 바꾸기…", "Find Next": "다음 찾기",
    "Find Previous": "이전 찾기", "Use Selection for Find": "선택 부분으로 찾기", "Jump to Selection": "선택 부분으로 이동",
    "Spelling and Grammar": "맞춤법 및 문법", "Spelling": "맞춤법", "Show Spelling and Grammar": "맞춤법 및 문법 보기",
    "Check Document Now": "지금 문서 검사", "Check Spelling While Typing": "입력하는 동안 맞춤법 검사",
    "Check Grammar With Spelling": "맞춤법과 문법 함께 검사", "Correct Spelling Automatically": "자동으로 맞춤법 수정",
    "Substitutions": "대치", "Show Substitutions": "대치 보기", "Smart Copy/Paste": "스마트 복사하기/붙여넣기",
    "Smart Quotes": "스마트 인용", "Smart Dashes": "스마트 대시", "Smart Links": "스마트 링크",
    "Data Detectors": "데이터 인식기", "Text Replacement": "텍스트 대치", "Transformations": "변환",
    "Make Upper Case": "대문자로 만들기", "Make Lower Case": "소문자로 만들기", "Capitalize": "첫 글자를 대문자로",
    "Speech": "말하기", "Start Speaking": "말하기 시작", "Stop Speaking": "말하기 중단",
    "View": "보기", "Enter Full Screen": "전체 화면 시작", "Window": "윈도우", "Minimize": "최소화",
    "Zoom": "확대/축소", "Bring All to Front": "모두 앞으로 가져오기", "Help": "도움말",
}
PBXPROJ = "flutter/macos/Runner.xcodeproj/project.pbxproj"

here = pathlib.Path(__file__).resolve().parent


def replace(path, old, new, count=1):
    p = pathlib.Path(path)
    data = p.read_bytes()
    found = data.count(old.encode())
    assert found == count, f"{path}: expected {count} of {old!r}, found {found}"
    p.write_bytes(data.replace(old.encode(), new.encode()))


for edit in EDITS:
    replace(*edit)
replace(PBXPROJ, "PRODUCT_BUNDLE_IDENTIFIER = com.carriez.rustdesk;", f"PRODUCT_BUNDLE_IDENTIFIER = {BUNDLE_ID};", 3)
xib = pathlib.Path(XIB).read_text(encoding="utf-8")
for english, korean in MENU.items():
    assert f'title="{english}"' in xib, english
    xib = xib.replace(f'title="{english}"', f'title="{korean}"')
pathlib.Path(XIB).write_text(xib, encoding="utf-8")
shutil.copytree(here / "overlay", ".", dirs_exist_ok=True)
print("patched", NAME)
