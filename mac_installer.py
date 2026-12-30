"""Wraps NAHEE-DRIVER.app in an installer app that asks for a password first. Runs on Linux.

mac_installer.py NAHEE-DRIVER-Mac-app.zip OUT.zip RCODESIGN install-password.txt PICTURE.png...
The password and pictures are not in the repository. Needs: pip install ziglang
"""
import pathlib
import plistlib
import shutil
import subprocess
import sys
import tempfile

app_zip, out, rcodesign, password, *pictures = sys.argv[1:]
NAME = "Install NAHEE-DRIVER"

SCRIPT = r'''#!/bin/sh
cd "$(dirname "$0")" || exit 1

dialog() { # text, buttons and other options
  /usr/bin/osascript - "$1" "$PWD/AppIcon.icns" <<EOF
on run {message, iconPath}
  tell current application to activate
  set answer to display dialog message with title "NAHEE DRIVER 설치" with icon (POSIX file iconPath) $2
  try
    return text returned of answer
  on error
    return button returned of answer
  end try
end run
EOF
}

fail() { dialog "설치하지 못했습니다. $1" 'buttons {"확인"} default button 1'; exit 1; }

ask='당신만의 비밀번호를 입력해주세요!
당신은 이미 비밀번호를 알고 있습니다:)'
text=$ask
while :; do
  input=$(dialog "$text" 'default answer "" with hidden answer buttons {"취소", "설치"} default button 2 cancel button 1') || exit 0
  [ "$input" = "$(cat install-password.txt)" ] && break
  text="비밀번호가 맞지 않습니다.

$ask"
done

app=/Applications/NAHEE-DRIVER.app
pkill -x NAHEE-DRIVER
rm -rf "$app" && ditto --noqtn NAHEE-DRIVER.app "$app" || fail "응용 프로그램 폴더에 쓸 수 없습니다."
# Pictures the user has changed stay as they are
mkdir -p "$HOME/Pictures/NAHEE-DRIVER"
for f in pictures/*; do
  [ -e "$HOME/Pictures/NAHEE-DRIVER/${f##*/}" ] || cp "$f" "$HOME/Pictures/NAHEE-DRIVER/"
done
[ "$(dialog "설치가 끝났습니다!" 'buttons {"닫기", "열기"} default button 2')" = "열기" ] && open "$app"
exit 0
'''

with tempfile.TemporaryDirectory() as tmp:
    tmp = pathlib.Path(tmp)
    contents = tmp / f"{NAME}.app/Contents"
    resources = contents / "Resources"
    (resources / "pictures").mkdir(parents=True)
    (contents / "MacOS").mkdir()
    # Info-ZIP keeps the symlinks and modes the app's signature depends on
    subprocess.run(["unzip", "-q", app_zip, "-d", resources], check=True)
    shutil.copy(resources / "NAHEE-DRIVER.app/Contents/Resources/AppIcon.icns", resources)
    (resources / "install-password.txt").write_text(pathlib.Path(password).read_text().strip() + "\n")
    for picture in pictures:
        shutil.copy(picture, resources / "pictures")
    (resources / "install.sh").write_text(SCRIPT)
    subprocess.run([sys.executable, "-m", "ziglang", "cc", "-target", "aarch64-macos.12.3", "-Os", "-o",
                    contents / "MacOS/install", pathlib.Path(__file__).with_name("mac_launcher.c")], check=True)
    (contents / "Info.plist").write_bytes(plistlib.dumps({
        "CFBundleIdentifier": "com.naheedriver.installer", "CFBundleName": NAME, "CFBundleExecutable": "install",
        "CFBundleIconFile": "AppIcon.icns", "CFBundlePackageType": "APPL", "CFBundleShortVersionString": "1.5.5",
        "CFBundleVersion": "1", "LSMinimumSystemVersion": "12.3", "LSUIElement": True}))
    subprocess.run([rcodesign, "sign", "--exclude", "Contents/Resources/NAHEE-DRIVER.app",
                    "--exclude", "Contents/Resources/NAHEE-DRIVER.app/**", contents.parent], check=True)
    out = pathlib.Path(out).resolve()
    out.unlink(missing_ok=True)
    subprocess.run(["zip", "-qry", out, contents.parent.name], cwd=tmp, check=True)
