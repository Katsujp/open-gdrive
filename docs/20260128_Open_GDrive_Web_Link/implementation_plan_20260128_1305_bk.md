# 実装計画: Google Drive Web URL Opener (修正: フォルダURL対応)

Google Driveのローカルフォルダ/ファイルパスから、対応するWeb上のURLを特定し、ブラウザで開くツールを実装します。

## 変更履歴
- **Initial**: 初版作成
- **Update 1**: フォルダパス指定時に正しいフォルダビューが開くようにURL生成ロジックを修正。

## ユーザーレビューが必要な事項
> [!NOTE]
> **フォルダURL形式の変更**
> フォルダの場合は `.../file/d/{id}/view` ではなく `.../drive/folders/{id}` の形式を使用するようにPythonスクリプトを修正します。

## 提案される変更

### 1. open-gdrive (プロジェクトルート)

#### [MODIFY] [resolve_gdrive_url.py](file:///c:/Users/katsu/HOME/Workspace/antigravity/open-gdrive/resolve_gdrive_url.py)
URL生成ロジックに分岐を追加します。

**修正点:**
- `items` テーブルから取得済みの `is_folder` フラグを活用します。
- 最適な候補 (`best_candidate`) を特定する際、Resource IDだけでなく `is_folder` の値も保持するようにします。
- URL生成時に `is_folder` が真であれば `https://drive.google.com/drive/folders/{id}` を、そうでなければ従来通り `https://drive.google.com/file/d/{id}/view` を返します。

#### [NO CHANGE] [Open-GDriveWeb.ps1](file:///c:/Users/katsu/HOME/Workspace/antigravity/open-gdrive/Open-GDriveWeb.ps1)
変更はありません。

## 検証計画

### 手順書に基づく検証 (Manual Verification)
1.  **フォルダURL確認**:
    - Google Drive内のフォルダパスを引数に渡して実行し、ブラウザでフォルダの中身が表示される正しいページ（`.../drive/folders/...`）が開くことを確認します。
2.  **ファイルURL確認**:
    - 従来のファイルパス指定も引き続き正常にプレビュー画面が開くことを確認します。
