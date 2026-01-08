import objaverse
import random
import os
import shutil

def main():
    print("--- 3D Object Downloader (Objaverse 1.0) ---")
    
    # 1. Ask for search keyword
    keyword = input("🔍 What are you looking for? (e.g., car, skull, tree): ").strip().lower()
    if not keyword:
        print("Please enter a keyword.")
        return

    print("🚀 Loading database... (Scanning 15,000 random objects)")
    uids = objaverse.load_uids()
    
    random_uids = random.sample(uids, 15000) 
    annotations = objaverse.load_annotations(random_uids)

    # 2. Filter matches
    matches = []
    for uid, info in annotations.items():
        name = info.get("name", "Unknown").lower()
        tags = [t.get("name", "").lower() for t in info.get("tags", [])]
        
        # Check if keyword is in name or tags
        if keyword in name or any(keyword in t for t in tags):
            # Store readable data for the menu
            matches.append({
                "uid": uid,
                "name": info.get("name", "Unnamed Object"),
                "tags": tags[:3] # Just show first 3 tags
            })

    if not matches:
        print(f"❌ No matches found for '{keyword}'. Try a broader term.")
        return

    # 3. Browse Options
    print(f"\n✅ Found {len(matches)} matches. Here are the top 10:")
    display_limit = 10
    shown_matches = matches[:display_limit]

    for index, item in enumerate(shown_matches):
        print(f"  [{index + 1}] {item['name']} (Tags: {', '.join(item['tags'])})")

    # 4. Select Options
    selection = input("\n👉 Enter numbers to download (e.g. '1, 3' or 'all'): ").strip().lower()
    
    selected_uids = []
    if selection == 'all':
        selected_uids = [m['uid'] for m in shown_matches]
    else:
        try:
            indices = [int(x.strip()) for x in selection.split(",")]
            for i in indices:
                if 1 <= i <= len(shown_matches):
                    selected_uids.append(shown_matches[i-1]['uid'])
        except ValueError:
            print("❌ Invalid input. Please enter numbers separated by commas.")
            return

    if not selected_uids:
        print("No valid selection made.")
        return

    # 5. Choose Output Folder
    output_folder = f"./my_3d_models/{keyword}"
    # Create folder if it doesn't exist
    os.makedirs(output_folder, exist_ok=True)

    print(f"\n⬇️  Downloading {len(selected_uids)} files...")
    
    # Download (defaults to cache ~/.objaverse)
    objects = objaverse.load_objects(
        uids=selected_uids,
        download_processes=1
    )

    # 6. Move files to your custom folder
    print(f"📦 Moving files to {output_folder}...")

    # --- HELPER FUNCTION TO CLEAN NAMES ---
    def clean_filename(bad_name):
        # Keep only letters, numbers, spaces, dashes, and underscores
        return "".join(c for c in bad_name if c.isalnum() or c in (' ', '-', '_')).strip()

    saved_paths = []
    
    
    for uid, cached_path in objects.items():
        
        # 1. Get the readable name from annotations
        # If the annotation isn't found (rare), fallback to UID
        raw_name = annotations.get(uid, {}).get("name", uid)
        
        # 2. Sanitize it (remove slashes, emojis, etc.)
        safe_name = clean_filename(raw_name)
        
        # If the name ends up empty (e.g. was just emoji), fallback to UID
        if not safe_name:
            safe_name = uid

        filename = f"{safe_name}.glb"
        destination = os.path.join(output_folder, filename)
        
        counter = 1
        while os.path.exists(destination):
            # If "Chair.glb" exists, try "Chair_1.glb", then "Chair_2.glb"...
            filename = f"{safe_name}_{counter}.glb"
            destination = os.path.join(output_folder, filename)
            counter += 1
        
        # 4. Copy and Rename
        shutil.copy(cached_path, destination)
        saved_paths.append(destination)

    print("\n🎉 Done! Your files are ready:")
    for p in saved_paths:
        print(f"  - {p}")

if __name__ == "__main__":
    main()