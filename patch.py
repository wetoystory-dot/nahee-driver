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
shutil.copytree(here / "overlay", ".", dirs_exist_ok=True)
print("patched", NAME)
