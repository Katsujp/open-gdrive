# 実装計画: Google Drive Web URL Opener (高速化: 再帰SQL対応)

Google Driveのローカルフォルダ/ファイルパスから、対応するWeb上のURLを特定し、ブラウザで開くツールを実装します。

## 変更履歴
- **Initial**: 初版作成。
- **Update 1**: フォルダパス指定時に正しいフォルダビュー（`drive/folders/...`）が開くように修正。
- **Update 2**: 処理速度向上のため、パス解析ロジックを再帰SQLクエリ (Recursive CTE) に変更。

## ユーザーレビューが必要な事項
> [!TIP]
> **パフォーマンスの最適化**
> 現在のループ処理（Python側で繰り返しDB問い合わせを行う方式）を廃止し、**SQLiteの再帰共通テーブル式 (Recursive CTE)** を使用します。
> これにより、たった1回のSQLクエリで「ファイル名からルートまでのフルパス」を構築・取得できるようになり、データベースアクセスのオーバーヘッドが劇的に削減されます。

## 提案される変更

### 1. open-gdrive (プロジェクトルート)

#### [MODIFY] [resolve_gdrive_url.py](file:///c:/Users/katsu/HOME/Workspace/antigravity/open-gdrive/resolve_gdrive_url.py)
パス解決ロジック `resolve_path_to_url` 関数を全面的に書き換えます。

**修正点:**
- **Recursive CTEの実装**:
    - 指定されたファイル名 (`local_title`) を持つエントリを起点とします。
    - `stable_parents` テーブルと `items` テーブルを再帰的に結合し、親ディレクトリをルートまで遡ります。
    - SQL内でパス文字列を結合し、ローカルの入力パスと比較可能な形にします。
- **マッチングロジックの簡略化**:
    - SQLの結果として得られた「DB上のフルパス」と「入力されたローカルパス」を比較し、最も一致する（あるいは完全に一致する）候補を即座に採用します。
    - 以前のようなPython側でのループ処理は不要となります。

#### [NO CHANGE] [Open-GDriveWeb.ps1](file:///c:/Users/katsu/HOME/Workspace/antigravity/open-gdrive/Open-GDriveWeb.ps1)
変更はありません。

## 検証計画

### 手順書に基づく検証 (Manual Verification)
1.  **速度体感の確認**:
    - 以前は数秒かかっていたような深い階層のファイルが、瞬時（またはそれに近い速度）で開くかを体感で確認します。
    - 特に、同名のファイルが多数存在するケースでの改善を確認します。
2.  **既存機能の回帰テスト**:
    - 正常系: ファイルおよびフォルダが正しく開くこと。
    - 異常系: 存在しないファイルなどで正しくエラーになること。
