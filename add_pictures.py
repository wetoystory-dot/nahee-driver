"""Puts pictures and install-password.txt into a built NAHEE-DRIVER-Windows.exe, no rebuild needed.

add_pictures.py IN.exe OUT.exe RUSTDESK_CHECKOUT FILE...   (pip install lief brotli)
The blob is RustDesk's own per-customer package, see libs/portable/src/bin_reader.rs.
"""
import pathlib
import shutil
import subprocess
import sys
import tempfile

import lief

exe_in, exe_out, checkout, *pictures = sys.argv[1:]
RT_RCDATA, EN_US = 10, 1033

with tempfile.TemporaryDirectory() as tmp:
    folder = pathlib.Path(tmp, "app")
    (folder / "pictures").mkdir(parents=True)
    (folder / "NAHEE-DRIVER.exe").touch()  # names the program, not packed
    for picture in pictures:
        shutil.copy(picture, folder / "pictures")
    blob = pathlib.Path(tmp, "blob")
    subprocess.run([sys.executable, pathlib.Path(checkout, "libs/portable/generate.py"),
                    "-f", folder, "-e", "NAHEE-DRIVER.exe", "--exclude-exe", "--package", blob], check=True)
    data = blob.read_bytes()


def node(parent, child, name=None):
    if name:
        child.name = name
    return parent.add_child(child)


pe = lief.PE.parse(exe_in)
rcdata = next((c for c in pe.resources.childs if c.id == RT_RCDATA), None) or node(
    pe.resources, lief.PE.ResourceDirectory(RT_RCDATA))
package = node(rcdata, lief.PE.ResourceDirectory(0), "RDPKG")
node(package, lief.PE.ResourceData(list(data), 0)).id = EN_US
# lief counts the named entry as a numbered one, and Windows then cannot find it
rcdata.numberof_name_entries += 1
rcdata.numberof_id_entries -= 1
config = lief.PE.Builder.config_t()
config.resources = True
pe.write(exe_out, config)

written = lief.PE.parse(exe_out)  # keep it alive: its nodes point into it
found = [bytes(lang.content) for t in written.resources.childs
         if t.id == RT_RCDATA and t.numberof_name_entries == 1
         for n in t.childs if n.has_name and n.name == "RDPKG" for lang in n.childs]
assert found == [data], "the package did not survive writing"
print("added", [pathlib.Path(p).name for p in pictures])
