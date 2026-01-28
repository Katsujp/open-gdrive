import sqlite3
import os
import sys
import glob

def get_drive_fs_dir():
    """Google Drive for Desktopのデータディレクトリを取得する"""
    local_app_data = os.environ.get('LOCALAPPDATA')
    if not local_app_data:
        raise Exception("LOCALAPPDATA environment variable not found.")
    
    base_dir = os.path.join(local_app_data, 'Google', 'DriveFS')
    
    # 21桁の数字（ユーザーID）のフォルダを探す
    user_dirs = glob.glob(os.path.join(base_dir, '[0-9]' * 21))
    
    if not user_dirs:
        raise Exception("Google Drive for Desktop user directory not found.")
    
    # 複数のユーザーがいる場合は、更新日時が新しいもの、あるいはリストの最初を使用する（簡易実装）
    # 必要に応じてユーザーに選択させるロジックを追加可能
    return user_dirs[0]

def resolve_path_to_url(target_path):
    """ローカルパスをGoogle DriveのURLに変換する"""
    
    # パスの正規化
    abs_path = os.path.abspath(target_path)
    if not os.path.exists(abs_path):
        print(f"Error: Path does not exist: {abs_path}")
        return None

    filename = os.path.basename(abs_path)
    
    drive_fs_dir = get_drive_fs_dir()
    db_path = os.path.join(drive_fs_dir, 'metadata_sqlite_db')
    
    if not os.path.exists(db_path):
        print(f"Error: Database not found: {db_path}")
        return None

    try:
        # 読み取り専用で開く（URIモード）
        conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
        cursor = conn.cursor()

        # Recursive CTE to build full paths for all candidates in one query
        # 1. Select all items matching the filename (trashed=0)
        # 2. Recursively join with stable_parents and items to walk up the tree
        # 3. Concatenate local_title to build the full relative path from some root
        query = """
        WITH RECURSIVE candidate_paths(original_stable_id, current_stable_id, partial_path, resource_id, is_folder, mime_type) AS (
            SELECT 
                stable_id, 
                stable_id, 
                local_title, 
                id, 
                is_folder,
                mime_type
            FROM items 
            WHERE local_title = ? COLLATE NOCASE AND trashed = 0

            UNION ALL

            SELECT 
                c.original_stable_id,
                p.parent_stable_id,
                i.local_title || '\\' || c.partial_path,
                c.resource_id,
                c.is_folder,
                c.mime_type
            FROM candidate_paths c
            JOIN stable_parents p ON c.current_stable_id = p.item_stable_id
            JOIN items i ON p.parent_stable_id = i.stable_id
        )
        SELECT partial_path, resource_id, is_folder, mime_type 
        FROM candidate_paths
        """
        
        cursor.execute(query, (filename,))
        rows = cursor.fetchall()
        
        conn.close()

        if not rows:
            print(f"Error: File '{filename}' not found in Drive database.")
            return None

        # Filter to find the best matching path
        # candidates_map: { resource_id: (longest_path_str, is_folder, mime_type) }
        candidates_map = {}
        
        for path_str, rid, is_folder, mime_type in rows:
            if rid not in candidates_map:
                candidates_map[rid] = (path_str, is_folder, mime_type)
            else:
                if len(path_str) > len(candidates_map[rid][0]):
                    candidates_map[rid] = (path_str, is_folder, mime_type)

        # Now check which candidate matches the input path suffix best.
        # Instead of strict string endswith, we compare path components from the end.
        # This handles the case where local root is "My Drive" (JP) vs DB "My Drive" (EN).
        
        best_candidate = None
        max_score = 0
        
        # Normalize target path components
        norm_abs_path = abs_path.lower().replace('/', '\\')
        target_parts = [p for p in norm_abs_path.split('\\') if p]
        
        # Debug info container
        debug_candidates = []

        for rid, (path_str, is_folder, mime_type) in candidates_map.items():
            # DB path uses backslashes usually, but ensure consistency
            cand_path_norm = path_str.lower().replace('/', '\\')
            
            # DB path might contain the filename at the end, usually it does because we built it.
            candidate_parts = [p for p in cand_path_norm.split('\\') if p]
            
            # Calculate score: number of matching components from the end
            score = 0
            t_idx = len(target_parts) - 1
            c_idx = len(candidate_parts) - 1
            
            while t_idx >= 0 and c_idx >= 0:
                if target_parts[t_idx] == candidate_parts[c_idx]:
                    score += 1
                    t_idx -= 1
                    c_idx -= 1
                else:
                    break
            
            debug_candidates.append(f"Rid: {rid}, Path: {path_str}, Score: {score}")

            if score > max_score:
                max_score = score
                best_candidate = (rid, is_folder, mime_type)
        
        # Heuristic: If we have a match, usually score >= 1 (filename matches).
        # We take the best score.
        
        # Fallback: if single candidate exists and we didn't get a "good" score for some reason 
        # (though sql filter should guarantee local_title match, so score >= 1 is expected),
        # take it.
        if not best_candidate and len(candidates_map) == 1:
             rid = list(candidates_map.keys())[0]
             best_candidate = (rid, candidates_map[rid][1], candidates_map[rid][2])

        if best_candidate:
            resource_id, is_folder_flag, mime_type = best_candidate
            
            if is_folder_flag:
                return f"https://drive.google.com/drive/folders/{resource_id}"
            
            # Google Docs formats
            if mime_type == 'application/vnd.google-apps.document':
                return f"https://docs.google.com/document/d/{resource_id}/edit"
            elif mime_type == 'application/vnd.google-apps.spreadsheet':
                return f"https://docs.google.com/spreadsheets/d/{resource_id}/edit"
            elif mime_type == 'application/vnd.google-apps.presentation':
                return f"https://docs.google.com/presentation/d/{resource_id}/edit"
            
            # Microsoft Office formats
            office_mimes = [
                'application/vnd.openxmlformats-officedocument.wordprocessingml.document', # .docx
                'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',      # .xlsx
                'application/vnd.openxmlformats-officedocument.presentationml.presentation' # .pptx
            ]
            
            if mime_type in office_mimes:
                 return f"https://drive.google.com/file/d/{resource_id}/edit"

            # Default
            return f"https://drive.google.com/file/d/{resource_id}/view"
        else:
            print("Error: Could not resolve specific file path from candidates.", file=sys.stderr)
            print("DEBUG: Candidates examined:", file=sys.stderr)
            for c in debug_candidates:
                print(f"  - {c}", file=sys.stderr)
            return None

    except sqlite3.Error as e:
        print(f"Database error: {e}", file=sys.stderr)
        return None

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python resolve_gdrive_url.py <local_path>")
        sys.exit(1)
    
    target_path = sys.argv[1]
    url = resolve_path_to_url(target_path)
    
    if url:
        print(url)
    else:
        sys.exit(1)
