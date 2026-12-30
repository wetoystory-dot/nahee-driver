import 'dart:io';

import 'package:bot_toast/bot_toast.dart';
import 'package:flutter/material.dart';

/// The picture [name].png on this computer, or null when there is none.
/// Windows: next to the program, put there by add_pictures.py. macOS: ~/Pictures/NAHEE-DRIVER.
Widget? statusPicture(String name, {double? width = 480, double? height}) {
  final dir = Platform.isWindows
      ? '${File(Platform.resolvedExecutable).parent.path}/pictures'
      : '${Platform.environment['HOME']}/Pictures/NAHEE-DRIVER';
  final file = File('$dir/$name.png');
  if (!file.existsSync()) return null;
  return Image.file(file,
      width: width,
      height: height,
      errorBuilder: (_, __, ___) => const SizedBox());
}

/// On the controlling computer. Clicks go through to the remote screen.
void showConnectedPicture() {
  final picture = statusPicture('connected');
  if (picture == null) return;
  BotToast.showCustomLoading(
      toastBuilder: (_) => picture,
      duration: const Duration(seconds: 2),
      allowClick: true,
      ignoreContentClick: true);
}

/// On the computer being controlled. A click closes it.
void showStartPopup() {
  final picture = statusPicture('start');
  if (picture == null) return;
  BotToast.showCustomLoading(
      toastBuilder: (_) => Material(
          color: Colors.white,
          child: Padding(
              padding: const EdgeInsets.all(16),
              child: Column(mainAxisSize: MainAxisSize.min, children: [
                Flexible(child: picture),
                const SizedBox(height: 12),
                const Text("지금부터 '행디'님의 원격이 시작합니다!\n나희 드라이버 출발!~",
                    textAlign: TextAlign.center,
                    style: TextStyle(
                        color: Colors.black,
                        fontSize: 14,
                        fontWeight: FontWeight.bold)),
              ]))),
      duration: const Duration(seconds: 5),
      clickClose: true);
}
