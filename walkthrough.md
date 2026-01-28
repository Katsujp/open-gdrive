# open-g 使用手順書

Google Drive内のファイルやフォルダのローカルパスから、Webブラウザで直接Google Driveを開くツールの使用方法です。

## 基本的な使い方

PowerShellにて以下のコマンドを実行してください。

```powershell
.\open-g.ps1 "G:\マイドライブ\Documents\ProjectA\report.docx"
```

成功すると、既定のWebブラウザが起動し、該当ファイルのプレビュー画面が開きます。

**フォルダのサポート:**
フォルダのパスを指定した場合、Google Drive上のフォルダページ (`.../drive/folders/...`) が開きます。

## クイックアクションへの登録 (推奨)

Windows の「送る (SendTo)」メニューに登録すると便利です。

1.  `open-g.ps1` のショートカットを作成します。
2.  `Windows + R` キーを押し、`shell:sendto` と入力してEnterを押します。
3.  開いたフォルダにショートカットを移動します。
4.  これで、ファイルやフォルダを右クリック > 送る > `open-g` で開けるようになります。

## WSL2 (Ranger) からの利用

WSL2上の `ranger` から呼び出すための `rifle.rc` 設定です。
`powershell.exe` にパスが通っていない場合でも動作するよう、フルパスでの指定を推奨します。

**前提:**
`open-g.ps1` および `resolve_gdrive_url.py` が `C:\Users\katsu\HOME\Apps\open-g\` に配置されていること。

**`~/.config/ranger/rifle.rc` への追記:**

```conf
# Open with open-g (Google Drive Web)
# WSL2からWindowsのPowerShell経由で呼び出します。
# 選択したファイルを wslpath でWindows形式パスに変換して渡します。
label open-g = /mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe -NoProfile -ExecutionPolicy Bypass -File 'C:\Users\katsu\HOME\Apps\open-g\open-g.ps1' "$(wslpath -w "$@")"
```

**使い方:**
rangerでファイルを選択し、`:open_with open-g` と入力するか、`r` キーを押して `open-g` というラベルを選択してください。

## トラブルシューティング

**エラー: "File '...' not found in Drive database."**
- 対象のファイルがGoogle Driveの同期対象フォルダにあるか確認してください。
- 同期が完了しているか確認してください。

**エラー: "Multiple files found..."**
- 同じ名前のファイルが複数存在し、パスの特定に失敗しました。パスを一意に特定できるよう、親フォルダも含めた構造を確認してください。

**動作環境**
- Windows 10/11
- Google Drive for Desktop
- Python 3.x
