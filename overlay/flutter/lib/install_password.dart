import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_hbb/common.dart';

/// Asks for the password in pictures/install-password.txt next to the program, put there by
/// add_pictures.py. Without that file nothing is asked.
Future<bool> confirmInstallPassword(BuildContext context) async {
  final file = File(
      '${File(Platform.resolvedExecutable).parent.path}/pictures/install-password.txt');
  if (!file.existsSync()) return true;
  final password = file.readAsStringSync().trim();
  final input = TextEditingController();
  final focus = FocusNode();
  String? error;
  final confirmed = await showDialog<bool>(
      context: context,
      builder: (context) => StatefulBuilder(builder: (context, setState) {
            submit() {
              if (input.text.trim() == password) {
                Navigator.of(context).pop(true);
              } else {
                input.clear();
                focus.requestFocus();
                setState(() => error = '비밀번호가 맞지 않습니다. 다시 입력해주세요.');
              }
            }

            return AlertDialog(
              title: const Text('NAHEE DRIVER 설치'),
              content: Column(mainAxisSize: MainAxisSize.min, children: [
                const Text('당신만의 비밀번호를 입력해주세요!\n당신은 이미 비밀번호를 알고 있습니다:)'),
                const SizedBox(height: 12),
                TextField(
                    controller: input,
                    focusNode: focus,
                    autofocus: true,
                    obscureText: true,
                    onSubmitted: (_) => submit(),
                    decoration: InputDecoration(errorText: error)),
              ]),
              actions: [
                dialogButton('Cancel',
                    isOutline: true,
                    onPressed: () => Navigator.of(context).pop(false)),
                dialogButton('OK', onPressed: submit),
              ],
            );
          }));
  return confirmed == true;
}
